"""학생 이름 정제 유틸리티."""

from __future__ import annotations

import re

# 예: 홍길동(12), 홍길동 ( 12 )
_PAREN_NUMBER_PATTERN = re.compile(r"\s*\(\s*\d+\s*\)\s*")


def clean_student_name(raw_name: object) -> str:
    """이름 문자열에서 괄호 안 번호를 제거하고 공백을 정리한다."""
    if raw_name is None:
        return ""

    name = str(raw_name).strip()
    if not name:
        return ""

    name = _PAREN_NUMBER_PATTERN.sub("", name)
    # 연속 공백 정리
    return " ".join(name.split())
