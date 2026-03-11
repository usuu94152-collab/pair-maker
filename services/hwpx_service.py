"""향후 HWPX 생성 연동을 위한 플레이스홀더 서비스.

v1에서는 실제 HWPX 파일 생성 대신 템플릿 플레이스홀더 렌더링 결과를 반환한다.
향후에는 아래 흐름으로 확장 가능:
1) HWPX 템플릿(zip) 로딩
2) 내부 XML(content.hpf 등)에서 플레이스홀더 치환
3) 페이지/문단 복제 후 학생별 데이터 바인딩
4) 재압축 후 .hwpx 파일 출력
"""

from __future__ import annotations

from dataclasses import asdict

from services.certificate_service import CertificateData

PLACEHOLDER_MAP = {
    "grade": "{{GRADE}}",
    "class_number": "{{CLASS}}",
    "name": "{{NAME}}",
    "role": "{{ROLE}}",
    "appointment_text": "{{APPOINTMENT_TEXT}}",
    "date": "{{DATE}}",
}


def render_template_text(template_text: str, certificate: CertificateData) -> str:
    """텍스트 기반 템플릿 치환(데모/검증용)."""
    data = asdict(certificate)
    rendered = template_text
    for key, placeholder in PLACEHOLDER_MAP.items():
        rendered = rendered.replace(placeholder, str(data[key]))
    return rendered


def generate_hwpx_stub(certificates: list[CertificateData]) -> list[str]:
    """향후 HWPX 어댑터 대체 예정인 임시 렌더링 함수."""
    sample_template = (
        "[임명장]\n"
        "{{GRADE}}학년 {{CLASS}}반 {{NAME}}\n"
        "위 학생을 {{APPOINTMENT_TEXT}}(으)로 임명함.\n"
        "직책: {{ROLE}}\n"
        "일자: {{DATE}}"
    )
    return [render_template_text(sample_template, cert) for cert in certificates]
