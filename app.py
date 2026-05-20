from datetime import date

import pandas as pd
import streamlit as st


# ------------------------------------------------------------
# 실습용 병원 환자 관리 대시보드
# - 외부 DB를 사용하지 않습니다.
# - 환자 데이터는 Streamlit의 session_state에 임시 저장합니다.
# - 앱을 재시작하면 다시 샘플 데이터부터 시작할 수 있습니다.
# ------------------------------------------------------------


def create_sample_patients():
    """앱 최초 실행 시 사용할 샘플 환자 데이터를 만듭니다."""
    patients = [
        {
            "환자ID": "P001",
            "이름": "김민준",
            "나이": 45,
            "성별": "남",
            "진료과": "내과",
            "상태": "입원",
            "위험도": "중간",
            "방문일": "2026-05-12",
            "메모": "혈압 관찰 필요",
        },
        {
            "환자ID": "P002",
            "이름": "이서연",
            "나이": 32,
            "성별": "여",
            "진료과": "정형외과",
            "상태": "외래",
            "위험도": "낮음",
            "방문일": "2026-05-18",
            "메모": "무릎 통증 재진",
        },
        {
            "환자ID": "P003",
            "이름": "박지훈",
            "나이": 68,
            "성별": "남",
            "진료과": "응급의학과",
            "상태": "대기",
            "위험도": "높음",
            "방문일": "2026-05-19",
            "메모": "흉통 호소",
        },
        {
            "환자ID": "P004",
            "이름": "최하윤",
            "나이": 7,
            "성별": "여",
            "진료과": "소아청소년과",
            "상태": "입원",
            "위험도": "중간",
            "방문일": "2026-05-16",
            "메모": "고열 경과 확인",
        },
        {
            "환자ID": "P005",
            "이름": "정도윤",
            "나이": 54,
            "성별": "남",
            "진료과": "신경과",
            "상태": "퇴원",
            "위험도": "낮음",
            "방문일": "2026-05-08",
            "메모": "퇴원 후 외래 예약",
        },
    ]
    return pd.DataFrame(patients)


def initialize_session_state():
    """session_state에 환자 데이터가 없으면 샘플 데이터를 저장합니다."""
    if "patients_df" not in st.session_state:
        st.session_state.patients_df = create_sample_patients()


def get_next_patient_id():
    """현재 등록된 환자 수를 기준으로 다음 환자ID를 만듭니다."""
    next_number = len(st.session_state.patients_df) + 1
    return f"P{next_number:03d}"


def add_patient(name, age, gender, department, status, risk_level, visit_date, memo):
    """입력 폼에서 받은 환자 정보를 기존 DataFrame에 추가합니다."""
    new_patient = {
        "환자ID": get_next_patient_id(),
        "이름": name,
        "나이": age,
        "성별": gender,
        "진료과": department,
        "상태": status,
        "위험도": risk_level,
        "방문일": visit_date.strftime("%Y-%m-%d"),
        "메모": memo,
    }

    new_patient_df = pd.DataFrame([new_patient])
    st.session_state.patients_df = pd.concat(
        [st.session_state.patients_df, new_patient_df],
        ignore_index=True,
    )


def filter_patients(patients_df, department, status, risk_level, keyword):
    """필터 조건에 맞는 환자 목록만 반환합니다."""
    filtered_df = patients_df.copy()

    if department != "전체":
        filtered_df = filtered_df[filtered_df["진료과"] == department]

    if status != "전체":
        filtered_df = filtered_df[filtered_df["상태"] == status]

    if risk_level != "전체":
        filtered_df = filtered_df[filtered_df["위험도"] == risk_level]

    if keyword:
        name_match = filtered_df["이름"].str.contains(keyword, case=False, na=False)
        id_match = filtered_df["환자ID"].str.contains(keyword, case=False, na=False)
        filtered_df = filtered_df[name_match | id_match]

    return filtered_df


def show_summary(patients_df):
    """대시보드 상단에 핵심 숫자 지표를 보여줍니다."""
    total_count = len(patients_df)
    admitted_count = len(patients_df[patients_df["상태"] == "입원"])
    waiting_count = len(patients_df[patients_df["상태"] == "대기"])
    high_risk_count = len(patients_df[patients_df["위험도"] == "높음"])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("전체 환자", f"{total_count}명")
    col2.metric("입원 환자", f"{admitted_count}명")
    col3.metric("대기 환자", f"{waiting_count}명")
    col4.metric("고위험 환자", f"{high_risk_count}명")


def show_register_form():
    """사이드바에 새 환자 등록 폼을 표시합니다."""
    st.sidebar.header("환자 등록")

    with st.sidebar.form("register_form", clear_on_submit=True):
        name = st.text_input("이름")
        age = st.number_input("나이", min_value=0, max_value=120, value=30, step=1)
        gender = st.selectbox("성별", ["남", "여"])
        department = st.selectbox(
            "진료과",
            ["내과", "정형외과", "응급의학과", "소아청소년과", "신경과"],
        )
        status = st.selectbox("상태", ["대기", "외래", "입원", "퇴원"])
        risk_level = st.selectbox("위험도", ["낮음", "중간", "높음"])
        visit_date = st.date_input("방문일", value=date.today())
        memo = st.text_area("메모", placeholder="환자 특이사항을 간단히 입력하세요.")

        submitted = st.form_submit_button("등록")

    if submitted:
        if name.strip() == "":
            st.sidebar.error("이름을 입력해 주세요.")
        else:
            add_patient(
                name=name.strip(),
                age=age,
                gender=gender,
                department=department,
                status=status,
                risk_level=risk_level,
                visit_date=visit_date,
                memo=memo.strip(),
            )
            st.sidebar.success("환자가 등록되었습니다.")


def show_filters(patients_df):
    """환자 목록 위에 필터와 검색 입력창을 표시합니다."""
    st.subheader("환자 목록")

    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])

    departments = ["전체"] + sorted(patients_df["진료과"].unique().tolist())
    statuses = ["전체"] + sorted(patients_df["상태"].unique().tolist())
    risk_levels = ["전체", "높음", "중간", "낮음"]

    selected_department = col1.selectbox("진료과", departments)
    selected_status = col2.selectbox("상태", statuses)
    selected_risk = col3.selectbox("위험도", risk_levels)
    keyword = col4.text_input("검색", placeholder="환자ID 또는 이름 입력")

    return selected_department, selected_status, selected_risk, keyword


def show_charts(patients_df):
    """진료과별, 상태별 환자 수를 차트로 표시합니다."""
    st.subheader("환자 현황 차트")

    if patients_df.empty:
        st.info("차트로 표시할 환자 데이터가 없습니다.")
        return

    col1, col2 = st.columns(2)

    with col1:
        st.write("진료과별 환자 수")
        department_count = patients_df["진료과"].value_counts()
        st.bar_chart(department_count)

    with col2:
        st.write("상태별 환자 수")
        status_count = patients_df["상태"].value_counts()
        st.bar_chart(status_count)


def show_patient_detail(patients_df):
    """선택한 환자 한 명의 상세 정보를 표시합니다."""
    st.subheader("환자 상세 정보")

    if patients_df.empty:
        st.info("상세 정보를 볼 환자가 없습니다.")
        return

    patient_options = patients_df["환자ID"] + " - " + patients_df["이름"]
    selected_patient = st.selectbox("환자 선택", patient_options)
    selected_patient_id = selected_patient.split(" - ")[0]

    patient = patients_df[patients_df["환자ID"] == selected_patient_id].iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.write(f"**환자ID:** {patient['환자ID']}")
    col1.write(f"**이름:** {patient['이름']}")
    col1.write(f"**나이:** {patient['나이']}")

    col2.write(f"**성별:** {patient['성별']}")
    col2.write(f"**진료과:** {patient['진료과']}")
    col2.write(f"**상태:** {patient['상태']}")

    col3.write(f"**위험도:** {patient['위험도']}")
    col3.write(f"**방문일:** {patient['방문일']}")
    col3.write(f"**메모:** {patient['메모']}")


def main():
    """Streamlit 앱 실행 함수입니다."""
    st.set_page_config(
        page_title="병원 환자 관리 대시보드",
        page_icon="hospital",
        layout="wide",
    )

    initialize_session_state()

    st.title("병원 환자 관리 대시보드")
    st.caption("교육용 실습 프로젝트: 외부 DB 없이 pandas와 session_state로 동작합니다.")

    show_register_form()

    st.sidebar.divider()
    if st.sidebar.button("샘플 데이터로 초기화"):
        st.session_state.patients_df = create_sample_patients()
        st.sidebar.success("초기화되었습니다.")

    patients_df = st.session_state.patients_df

    show_summary(patients_df)
    st.divider()

    selected_department, selected_status, selected_risk, keyword = show_filters(
        patients_df
    )
    filtered_df = filter_patients(
        patients_df,
        selected_department,
        selected_status,
        selected_risk,
        keyword,
    )

    st.dataframe(filtered_df, use_container_width=True, hide_index=True)
    st.caption(f"현재 조건에 맞는 환자 수: {len(filtered_df)}명")

    st.divider()
    show_charts(filtered_df)

    st.divider()
    show_patient_detail(filtered_df)


if __name__ == "__main__":
    main()
