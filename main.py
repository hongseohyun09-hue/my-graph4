
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import io

# =====================================
# 1. 앱 기본 설정
# =====================================
st.set_page_config(
    page_title="K콘텐츠 서브제목 분석",
    page_icon="📊",
    layout="wide"
)

st.title("📊 K콘텐츠 서브제목 및 조회수 분석 대시보드")
st.write(
    "서브제목 길이별 회귀 분석 및 상관계수 분석을 제공합니다."
)

# =====================================
# 2. CSV 파일 업로드
# =====================================
st.sidebar.header("📂 데이터 업로드")

uploaded_file = st.sidebar.file_uploader(
    "분석할 CSV 파일을 선택하세요",
    type=["csv"]
)

if uploaded_file is None:
    st.info(
        "👈 왼쪽 메뉴에서 분석할 CSV 파일을 업로드하세요."
    )
    st.markdown("""
    ### 분석할 데이터 형식

    CSV 파일에는 다음 두 가지 정보가 필요합니다.

    - 서브제목
    - 조회수

    파일을 업로드하면 자동으로 상관관계 그래프가 만들어집니다.
    """)
    st.stop()

# =====================================
# 3. CSV 데이터 읽기
# =====================================
try:
    file_bytes = uploaded_file.getvalue()
    df = None

    for encoding in ["utf-8-sig", "cp949", "euc-kr"]:
        try:
            df = pd.read_csv(
                io.BytesIO(file_bytes),
                encoding=encoding
            )
            break
        except UnicodeDecodeError:
            continue

    if df is None:
        st.error("CSV 파일의 인코딩을 확인해 주세요.")
        st.stop()

except Exception as e:
    st.error(f"파일을 읽을 수 없습니다: {e}")
    st.stop()

if len(df.columns) < 2:
    st.error("분석에 필요한 열이 부족합니다.")
    st.stop()

# =====================================
# 4. 분석할 열 선택
# =====================================
st.sidebar.divider()
st.sidebar.subheader("⚙️ 분석 항목 설정")

def find_candidate(candidates, columns, default=0):
    for candidate in candidates:
        if candidate in columns:
            return list(columns).index(candidate)
    return default

subtitle_options = [
    "서브제목", "서브 제목", "subtitle", "sub_title"
]

views_options = [
    "조회수", "조회 수", "조회수(회)", "views", "view_count"
]

subtitle_index = find_candidate(
    subtitle_options, df.columns
)

views_index = find_candidate(
    views_options, df.columns,
    default=min(1, len(df.columns) - 1)
)

subtitle_col = st.sidebar.selectbox(
    "서브제목 열",
    df.columns,
    index=subtitle_index
)

views_col = st.sidebar.selectbox(
    "조회수 열",
    df.columns,
    index=views_index
)

if subtitle_col == views_col:
    st.error("서브제목 열과 조회수 열을 다르게 선택해 주세요.")
    st.stop()

# =====================================
# 5. 데이터 전처리
# =====================================
analysis_df = pd.DataFrame()

analysis_df["서브제목"] = (
    df[subtitle_col]
    .fillna("")
    .astype(str)
)

analysis_df["조회수"] = pd.to_numeric(
    df[views_col]
    .astype(str)
    .str.replace(r"[^\d.-]", "", regex=True),
    errors="coerce"
)

analysis_df["서브제목 길이"] = (
    analysis_df["서브제목"].str.len()
)

analysis_df = analysis_df[
    (analysis_df["서브제목 길이"] > 0)
    & (analysis_df["조회수"].notna())
].copy()

if len(analysis_df) < 2:
    st.error("유효한 데이터가 2개 이상 필요합니다.")
    st.stop()

x = analysis_df["서브제목 길이"]
y = analysis_df["조회수"]

# =====================================
# 6. 상관계수 계산
# =====================================
r = x.corr(y)

# =====================================
# 7. 상단 요약 통계
# =====================================
st.divider()

col1, col2, col3 = st.columns(3)

col1.metric(
    "서브제목 있는 간행물 수",
    f"{len(analysis_df):,}개"
)

col2.metric(
    "평균 서브제목 길이",
    f"{x.mean():.1f}자"
)

col3.metric(
    "평균 조회수",
    f"{y.mean():,.1f}회"
)

st.divider()

# =====================================
# 8. 산점도 및 회귀선
# =====================================
st.subheader("📖 서브제목 길이별 조회수 분석 및 상관계수")

st.caption(
    "[산점도 및 회귀선] 마우스를 점 위에 올리면 "
    "서브제목과 조회수 정보를 확인할 수 있습니다."
)

left, right = st.columns([2, 1])

with left:

    fig = go.Figure()

    # 산점도
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="markers",
            name="서브제목",
            text=analysis_df["서브제목"],
            marker=dict(
                color="purple",
                size=9,
                opacity=0.85
            ),
            hovertemplate=(
                "서브제목: %{text}<br>"
                "서브제목 길이: %{x}자<br>"
                "조회수: %{y:,.0f}회"
                "<extra></extra>"
            )
        )
    )

    # OLS 선형 회귀선
    if x.nunique() >= 2:
        slope, intercept = np.polyfit(x, y, 1)

        x_line = np.linspace(
            x.min(), x.max(), 100
        )

        y_line = slope * x_line + intercept

        fig.add_trace(
            go.Scatter(
                x=x_line,
                y=y_line,
                mode="lines",
                name="OLS 회귀선",
                line=dict(
                    color="purple",
                    width=2
                )
            )
        )

    fig.update_layout(
        title="서브제목 길이별 조회수 OLS 회귀선",
        xaxis_title="서브제목 길이 (글자수)",
        yaxis_title="조회수",
        template="plotly_white",
        height=520,
        hovermode="closest"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =====================================
# 9. 상관계수 분석 결과
# =====================================
with right:

    st.markdown("### 📊 상관계수 지표")

    if pd.isna(r):
        st.metric("상관계수 (r)", "계산 불가")
        st.warning("데이터의 변동이 없어 상관계수를 계산할 수 없습니다.")

    else:
        st.metric(
            "제목 길이와 조회수 상관계수 (r)",
            f"{r:.4f}"
        )

        if abs(r) < 0.1:
            st.info(
                "💡 상관계수가 0에 가까워 "
                "제목 길이와 조회수 간의 "
                "선형 관계가 뚜렷하지 않습니다."
            )

        elif r > 0:
            st.success(
                "양의 상관관계가 나타납니다. "
                "제목 길이가 길수록 조회수가 높아지는 경향입니다."
            )

        else:
            st.info(
                "음의 상관관계가 나타납니다. "
                "제목 길이가 길수록 조회수가 낮아지는 경향입니다."
            )

    st.markdown("### 💡 상관계수 해석")

    st.write("**+1** : 완벽한 양의 상관관계")
    st.write("**0** : 선형 상관관계 없음")
    st.write("**-1** : 완벽한 음의 상관관계")

    st.markdown("### 📈 분석 결과")

    if x.nunique() >= 2:
        st.write(f"회귀선 기울기: {slope:.2f}")
    else:
        st.write("회귀선: 계산 불가")

# =====================================
# 10. 원본 데이터 확인
# =====================================
st.divider()

with st.expander("📋 원본 데이터 확인"):
    st.dataframe(
        analysis_df,
        use_container_width=True
    )

with st.expander("📈 요약 통계 확인"):
    st.dataframe(
        analysis_df[
            ["서브제목 길이", "조회수"]
        ].describe(),
        use_container_width=True
    )

# =====================================
# 11. 분석 데이터 다운로드
# =====================================
csv_data = analysis_df.to_csv(
    index=False,
    encoding="utf-8-sig"
)

st.download_button(
    label="📥 분석 데이터 CSV 다운로드",
    data=csv_data,
    file_name="subtitle_analysis.csv",
    mime="text/csv"
)
