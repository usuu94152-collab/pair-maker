"""검증 서비스."""

from __future__ import annotations

from collections import Counter
from typing import Any

ALLOWED_ROLES = {"반장", "부반장"}


def validate_rows(rows: list[dict[str, Any]]) -> list[str]:
    """행 단위 유효성 오류 메시지(한국어)를 반환한다."""
    errors: list[str] = []

    key_counter = Counter(
        (
            str(r.get("학년", "")).strip(),
            str(r.get("반", "")).strip(),
            str(r.get("직책", "")).strip(),
            str(r.get("이름", "")).strip(),
        )
        for r in rows
    )

    for idx, row in enumerate(rows, start=1):
        grade = str(row.get("학년", "")).strip()
        class_number = str(row.get("반", "")).strip()
        role = str(row.get("직책", "")).strip()
        name = str(row.get("이름", "")).strip()

        if not grade.isdigit():
            errors.append(f"{idx}행: 학년은 숫자여야 합니다.")

        if not class_number.isdigit():
            errors.append(f"{idx}행: 반은 숫자여야 합니다.")

        if role not in ALLOWED_ROLES:
            errors.append(f"{idx}행: 직책은 반장 또는 부반장만 가능합니다.")

        if not name:
            errors.append(f"{idx}행: 이름이 비어 있습니다.")

        key = (grade, class_number, role, name)
        if key_counter[key] > 1:
            errors.append(f"{idx}행: 동일한 데이터가 중복되어 있습니다.")

    return errors
