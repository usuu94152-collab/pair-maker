# 학급 반장·부반장 임명장 생성기 (v1)

교사용 내부 업무를 위한 **웹앱(Streamlit)** 입니다.  
학급 조직도 엑셀을 여러 개 업로드하면 반장/부반장만 추출하고, 검토 후 임명장용 데이터를 생성할 수 있습니다.

## 프로젝트 목적
- 여러 학급 조직도(.xlsx)에서 반장/부반장만 자동 수집
- 웹 화면에서 표 형태로 검토/수정
- 검증 후 엑셀 다운로드
- 임명장 데이터(정렬/문구 포함) 생성
- 향후 HWPX 출력으로 확장 가능한 아키텍처 유지

## 설치
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 실행
```bash
streamlit run app.py
```

## 화면 구성(웹앱)
1. 조직도 엑셀 업로드
2. 조직도 분석
3. 추출 결과(편집 가능 테이블)
4. 오류 확인(검증 + 파싱 메시지)
5. 엑셀 저장
6. 임명장 데이터 생성/미리보기

## 폴더 구조
```text
project/
  app.py
  requirements.txt
  README.md
  parsers/
    excel_parser.py
  services/
    name_cleaner.py
    validation_service.py
    sorting_service.py
    certificate_service.py
    hwpx_service.py
  utils/
    file_utils.py
```

## 지원 기능 (v1)
- 다중 엑셀 업로드
- 반장/부반장 자동 추출
- 학년/반 탐지: 파일명, 시트명, 상단 셀 텍스트
- 이름 정제: `홍길동(12)` → `홍길동`
- 검증: 학년/반 숫자, 직책 허용값, 이름 공백, 중복
- 정렬: 학년↑ → 반↑ → 반장 → 부반장
- 엑셀 다운로드: `학급임원_추출결과.xlsx`
- 임명장 데이터 생성 (고정일: `2026년 3월 18일`)
- HWPX 연동 준비용 스텁 제공

## v1 한계
- 실제 `.hwpx` 파일 생성 미구현 (스텁만 제공)
- 양식이 크게 다른 조직표는 역할/이름 탐지 실패 가능
- 병합셀/복잡 레이아웃은 추가 규칙 보강 필요

## 향후 HWPX 생성 계획
`services/hwpx_service.py`에서 템플릿 렌더링 계층을 분리했습니다.

향후 구현 흐름:
1. HWPX 템플릿(zip) 로드
2. XML 내부 플레이스홀더 치환
   - `{{GRADE}}`, `{{CLASS}}`, `{{NAME}}`, `{{ROLE}}`, `{{APPOINTMENT_TEXT}}`, `{{DATE}}`
3. 학생 수만큼 문서 페이지 생성
4. 단일 HWPX 결과물로 재패키징
