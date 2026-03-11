"""정렬 서비스."""

from __future__ import annotations

from typing import Any

ROLE_ORDER = {"반장": 0, "부반장": 1}


def sort_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """학년/반/직책(반장→부반장) 순으로 정렬한다."""

    def _key(row: dict[str, Any]) -> tuple[int, int, int, str]:
        try:
            grade = int(str(row.get("학년", "")).strip())
        except (TypeError, ValueError):
            grade = 9999

        try:
            class_number = int(str(row.get("반", "")).strip())
        except (TypeError, ValueError):
            class_number = 9999

        role = str(row.get("직책", "")).strip()
        role_order = ROLE_ORDER.get(role, 9999)
        name = str(row.get("이름", "")).strip()
        return grade, class_number, role_order, name

    return sorted(rows, key=_key)
