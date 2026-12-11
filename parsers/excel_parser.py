"""조직도 엑셀 파서."""

from __future__ import annotations

import re
from dataclasses import dataclass
from io import BytesIO
from typing import Any

from openpyxl import load_workbook
from openpyxl.worksheet.worksheet import Worksheet

from services.name_cleaner import clean_student_name

ROLE_PATTERNS = {
    "반장": ["반장", "반 장"],
    "부반장": ["부반장", "부 반장", "부반 장"],
}

# 예시 허용: 1학년3반, 1 학년 3 반, 1-3반
GRADE_CLASS_REGEXES = [
    re.compile(r"(?P<grade>\d+)\s*학년\s*(?P<class_number>\d+)\s*반"),
    re.compile(r"(?P<grade>\d+)\s*[-/]\s*(?P<class_number>\d+)\s*반"),
]

# 기존 조직표 양식 대응용 fallback 위치(1-indexed)
FALLBACK_ROLE_CELLS = {
    "반장": [(4, 2), (5, 2), (6, 2)],
    "부반장": [(5, 2), (6, 2), (7, 2)],
}


@dataclass
class ParsedRow:
    grade: str
    class_number: str
    role: str
    name: str
    source_file: str
    source_sheet: str

    def to_dict(self) -> dict[str, str]:
        return {
            "학년": self.grade,
            "반": self.class_number,
            "직책": self.role,
            "이름": self.name,
            "원본파일": self.source_file,
            "시트명": self.source_sheet,
        }


def _normalize_text(value: Any) -> str:
    return "".join(str(value or "").split())


def _detect_grade_class(text_candidates: list[str]) -> tuple[str, str]:
    for text in text_candidates:
        normalized = str(text)
        for regex in GRADE_CLASS_REGEXES:
            match = regex.search(normalized)
            if match:
                return match.group("grade"), match.group("class_number")
    return "", ""


def _is_role_label(candidate: str, role_labels: list[str]) -> bool:
    return bool(candidate) and candidate in role_labels


def _find_name_near_cell(ws: Worksheet, row: int, col: int, role_labels: list[str]) -> str:
    neighbors = [
        (0, 1),
        (0, 2),
        (0, 3),
        (1, 0),
        (1, 1),
        (1, 2),
        (-1, 0),
        (0, -1),
    ]
    for dr, dc in neighbors:
        r = row + dr
        c = col + dc
        if r < 1 or c < 1:
            continue
        cleaned = clean_student_name(ws.cell(row=r, column=c).value)
        normalized = _normalize_text(cleaned)
        if cleaned and not _is_role_label(normalized, role_labels):
            return cleaned
    return ""


def _find_name_by_role_cells(ws: Worksheet, role: str) -> str:
    labels = [_normalize_text(label) for label in ROLE_PATTERNS[role]]

    # 1) 전체 시트에서 역할 라벨 탐색
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
        for cell in row:
            cell_text = _normalize_text(cell.value)
            if not _is_role_label(cell_text, labels):
                continue
            found = _find_name_near_cell(ws, cell.row, cell.column, labels)
            if found:
                return found

    # 2) fallback 위치 기반 추출
    for r, c in FALLBACK_ROLE_CELLS.get(role, []):
        cleaned = clean_student_name(ws.cell(row=r, column=c).value)
        if cleaned:
            return cleaned

    return ""


def parse_excel_file(file_name: str, file_bytes: bytes) -> tuple[list[dict[str, str]], list[str]]:
    """한 개 엑셀 파일에서 반장/부반장 데이터를 추출한다."""
    rows: list[dict[str, str]] = []
    messages: list[str] = []

    try:
        wb = load_workbook(filename=BytesIO(file_bytes), data_only=True)
    except Exception:
        return [], [f"{file_name}: 파일을 읽을 수 없습니다."]

    for ws in wb.worksheets:
        text_candidates = [file_name, ws.title]
        for row in ws.iter_rows(min_row=1, max_row=min(12, ws.max_row), min_col=1, max_col=min(10, ws.max_column)):
            for cell in row:
                if cell.value:
                    text_candidates.append(str(cell.value))

        grade, class_number = _detect_grade_class(text_candidates)
        if not grade or not class_number:
            messages.append(f"{file_name} / {ws.title}: 학년/반 정보를 찾지 못했습니다.")

        for role in ["반장", "부반장"]:
            name = _find_name_by_role_cells(ws, role)
            if not name:
                messages.append(f"{file_name} / {ws.title}: {role} 이름을 찾지 못했습니다.")
                continue

            rows.append(
                ParsedRow(
                    grade=grade,
                    class_number=class_number,
                    role=role,
                    name=name,
                    source_file=file_name,
                    source_sheet=ws.title,
                ).to_dict()
            )

    return rows, messages


def parse_multiple_excel_files(uploaded_files: list[Any]) -> tuple[list[dict[str, str]], list[str]]:
    all_rows: list[dict[str, str]] = []
    messages: list[str] = []

    for uploaded_file in uploaded_files:
        file_bytes = uploaded_file.read()
        rows, file_messages = parse_excel_file(uploaded_file.name, file_bytes)
        all_rows.extend(rows)
        messages.extend(file_messages)

    return all_rows, messages
