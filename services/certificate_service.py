"""임명장 데이터 생성 서비스."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from services.sorting_service import sort_rows

ROLE_TO_APPOINTMENT_TEXT = {
    "반장": "학급 반장",
    "부반장": "학급 부반장",
}


@dataclass
class CertificateData:
    grade: int
    class_number: int
    role: str
    name: str
    appointment_text: str
    date: str


def build_certificate_data(
    rows: list[dict[str, Any]],
    issue_date: str = "2026년 3월 18일",
) -> list[CertificateData]:
    """검토 완료된 행 데이터를 임명장 데이터로 변환한다."""
    result: list[CertificateData] = []
    for row in sort_rows(rows):
        role = str(row.get("직책", "")).strip()
        result.append(
            CertificateData(
                grade=int(str(row.get("학년", "")).strip()),
                class_number=int(str(row.get("반", "")).strip()),
                role=role,
                name=str(row.get("이름", "")).strip(),
                appointment_text=ROLE_TO_APPOINTMENT_TEXT.get(role, role),
                date=issue_date,
            )
        )
    return result


def certificate_to_dicts(certificates: list[CertificateData]) -> list[dict[str, Any]]:
    """다운로드/미리보기를 위한 dict 리스트로 변환한다."""
    return [asdict(item) for item in certificates]
