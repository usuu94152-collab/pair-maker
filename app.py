from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from parsers.excel_parser import parse_multiple_excel_files
from services.certificate_service import build_certificate_data, certificate_to_dicts
from services.hwpx_service import generate_hwpx_stub
from services.sorting_service import sort_rows
from services.validation_service import validate_rows
from utils.file_utils import dataframe_to_excel_bytes

st.set_page_config(page_title="학급 반장·부반장 임명장 생성기", page_icon="📄", layout="wide")


# ---------------------------
# Session state 초기화
# ---------------------------
for key, default in {
    "extracted_rows": [],
    "analysis_messages": [],
    "cert_preview": [],
    "hwpx_preview": [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


st.title("📄 학급 반장·부반장 임명장 생성기")
st.markdown("조직도 엑셀을 업로드하면 **반장/부반장만 자동 추출**하여 검토 후 임명장 데이터를 만들 수 있습니다.")

with st.container(border=True):
    st.subheader("1) 조직도 엑셀 업로드")
    uploaded_files = st.file_uploader(
        "조직도 엑셀 업로드 (.xlsx, 여러 파일 가능)",
        type=["xlsx"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        st.caption("업로드된 파일")
        st.write("\n".join([f"- {file.name}" for file in uploaded_files]))

    analyze_clicked = st.button("조직도 분석", type="primary", use_container_width=True)
    if analyze_clicked:
        if not uploaded_files:
            st.warning("먼저 엑셀 파일을 업로드해 주세요.")
        else:
            rows, messages = parse_multiple_excel_files(uploaded_files)
            st.session_state.extracted_rows = rows
            st.session_state.analysis_messages = messages
            st.session_state.cert_preview = []
            st.session_state.hwpx_preview = []

            if rows:
                st.success(f"분석 완료: {len(rows)}개 행을 추출했습니다.")
            else:
                st.warning("추출된 데이터가 없습니다. 파일 형식 또는 역할 표기(반장/부반장)를 확인해 주세요.")

st.subheader("2) 추출 결과")
if not st.session_state.extracted_rows:
    st.info("아직 추출된 데이터가 없습니다. 파일 업로드 후 '조직도 분석'을 눌러 주세요.")
    st.stop()

base_df = pd.DataFrame(st.session_state.extracted_rows)
preferred_cols = ["학년", "반", "직책", "이름", "원본파일", "시트명"]
existing_cols = [c for c in preferred_cols if c in base_df.columns]
base_df = base_df[existing_cols]

edited_df = st.data_editor(
    base_df,
    use_container_width=True,
    num_rows="dynamic",
    column_config={
        "학년": st.column_config.TextColumn("학년", help="숫자 입력"),
        "반": st.column_config.TextColumn("반", help="숫자 입력"),
        "직책": st.column_config.SelectboxColumn("직책", options=["반장", "부반장"]),
        "이름": st.column_config.TextColumn("이름", help="예: 홍길동"),
    },
    key="result_editor_v2",
)

validate_input = edited_df[["학년", "반", "직책", "이름"]].fillna("").to_dict(orient="records")
validation_errors = validate_rows(validate_input)
sorted_rows = sort_rows(validate_input)
sorted_df = pd.DataFrame(sorted_rows)

st.subheader("3) 오류 확인")
if st.session_state.analysis_messages:
    st.info("분석 중 안내 메시지")
    for message in st.session_state.analysis_messages:
        st.write(f"- {message}")

if validation_errors:
    st.error("검증 오류가 있습니다. 아래 항목을 수정해 주세요.")
    for error in validation_errors:
        st.write(f"- {error}")
else:
    st.success("검증 통과: 내보내기/임명장 생성을 진행할 수 있습니다.")

st.subheader("4) 엑셀로 저장")
excel_bytes = dataframe_to_excel_bytes(sorted_df)
st.download_button(
    label="학급임원_추출결과.xlsx 다운로드",
    data=excel_bytes,
    file_name="학급임원_추출결과.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
    disabled=bool(validation_errors),
)

st.subheader("5) 임명장 데이터 생성")
if st.button("임명장 데이터 생성", use_container_width=True):
    if validation_errors:
        st.warning("검증 오류를 먼저 수정해 주세요.")
    else:
        certificates = build_certificate_data(sorted_rows)
        st.session_state.cert_preview = certificate_to_dicts(certificates)
        st.session_state.hwpx_preview = generate_hwpx_stub(certificates)
        st.success(f"임명장 데이터 {len(certificates)}건을 생성했습니다.")

if st.session_state.cert_preview:
    st.subheader("6) 임명장 미리보기")
    preview_df = pd.DataFrame(st.session_state.cert_preview)
    st.dataframe(preview_df, use_container_width=True)

    st.download_button(
        label="임명장_미리보기.json 다운로드",
        data=json.dumps(st.session_state.cert_preview, ensure_ascii=False, indent=2),
        file_name="임명장_미리보기.json",
        mime="application/json",
    )

    with st.expander("HWPX 템플릿 치환 결과(스텁)"):
        st.caption("v1에서는 실제 HWPX 파일 생성 대신 텍스트 템플릿 치환 결과를 보여줍니다.")
        for idx, rendered in enumerate(st.session_state.hwpx_preview, start=1):
            st.code(f"[{idx}]\n{rendered}", language="text")
