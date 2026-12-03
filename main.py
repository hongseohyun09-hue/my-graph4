
import streamlit as st
import pandas as pd
import plotly.express as px
import os

# -----------------------------
# 1. 기본 설정
# -----------------------------
st.set_page_config(
    page_title="K콘텐츠 서브제목 분석",
    page_icon="📊",
    layout="wide"
)

st.title("📊 K콘텐츠 서브제목 및 연관 분석 대시보드")
st.write(
    "서브제목 길이별 회귀 분석 및 상관계수와 "
    "서브 카테고리별 키워드 연관 분석을 제공합니다."
)

# -----------------------------
# 2. 데이터 불러오기
# -----------------------------
st.sidebar.header("📂 데이터 불러오기")

uploaded_file = st.sidebar.file_uploader(
    "CSV 파일 업로드",
    type=["csv"]
)

@st.cache_data
def load_local_data():
    return pd.read_csv("data.csv", encoding="utf-8-sig")

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
elif os.path.exists("data.csv"):
    df = load_local_data()
else:
    st.warning(
        "GitHub 저장소에 main.py와 함께 data.csv를 올리거나 "
        "왼쪽 메뉴에서 CSV 파일을 업로드하세요."
    )
    st.stop()

# -----------------------------
# 3. 열 이름 설정
# -----------------------------
# 자동으로 비슷한 열 이름 찾기
subtitle_candidates = [
    "서브제목", "서브 제목", "subtitle", "sub_title"
]

views_candidates = [
    "조회수", "조회 수", "조회수(회)", "views", "view_count"
]

def find_column(candidates, columns):
    for name in candidates:
        if name in columns:
            return name
    return None

subtitle_col = find_column(subtitle_candidates, df.columns)
views_col = find_column(views_candidates, df.columns)

if subtitle_col is None or views_col is None:
    st.error(
        "서브제목 또는 조회수 열을 찾을 수 없습니다.\n\n"
        f"현재 CSV 열 이름: {list(df.columns)}"
    )
    st.stop()

# -----------------------------
# 4. 데이터 전처리
# -----------------------------
df[subtitle_col] = df[subtitle_col].fillna("").astype(str)

df[views_col] = pd.to_numeric(
    df[views_col].astype(str).str.replace(",", "", regex=False),
    errors="coerce"
)

df["서브제목 길이"] = df[subtitle_col].str.len()

df = df[
    (df["서브제목 길이"] > 0) &
    (df[views_col].notna())
].copy()

if len(df) < 2:
    st.error("분석할 데이터가 충분하지 않습니다.")
    st.stop()

# -----------------------------
# 5. 상단 요약 통계
# -----------------------------
st.divider()

col1, col2, col3 = st.columns(3)

col1.metric(
    "서브제목 있는 간행물 수",
    f"{len(df):,}개"
)

col2.metric(
    "평균 서브제목 길이",
    f"{df['서브제목 길이'].mean():.1f}자"
)

col3.metric(
    "평균 조회수",
    f"{df[views_col].mean():,.1f}회"
)

st.divider()

# -----------------------------
# 6. 상관계수 계산
# -----------------------------
r = df["서브제목 길이"].corr(df[views_col])

# -----------------------------
# 7. 산점도 및 회귀선
# -----------------------------
st.subheader("📖 서브제목 길이별 조회수 분석 및 상관계수")

st.caption(
    "[산점도 및 회귀선] 마우스를 올리면 상세 정보가 표시됩니다."
)

fig = px.scatter(
    df,
    x="서브제목 길이",
    y=views_col,
    hover_data=[subtitle_col],
    trendline="ols",
    title="서브제목 길이별 조회수 OLS 회귀선",
    labels={
        "서브제목 길이": "서브제목 길이 (글자수)",
        views_col: "조회수"
    }
)

fig.update_traces(
    marker=dict(
        color="purple",
        size=9,
        opacity=0.85
    ),
    selector=dict(mode="markers")
)

fig.update_layout(
    height=550,
    template="plotly_white",
    font=dict(family="Malgun Gothic"),
    showlegend=False
)

# -----------------------------
# 8. 그래프와 상관계수 나란히 표시
# -----------------------------
left, right = st.columns([2, 1])

with left:
    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:
    st.markdown("### 📊 상관계수 지표")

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
            "제목 길이가 길수록 조회수가 높아지는 경향이 있습니다."
        )

    else:
        st.info(
            "음의 상관관계가 나타납니다. "
            "제목 길이가 길수록 조회수가 낮아지는 경향이 있습니다."
        )

    st.markdown("### 💡 상관계수 해석")
    st.write("1에 가까울수록 강한 양의 상관관계")
    st.write("-1에 가까울수록 강한 음의 상관관계")
    st.write("0에 가까울수록 약한 선형 상관관계")

# -----------------------------
# 9. 원본 데이터
# -----------------------------
st.divider()

with st.expander("📋 원본 데이터 확인"):
    st.dataframe(
        df,
        use_container_width=True
    )

# -----------------------------
# 10. 요약 통계
# -----------------------------
with st.expander("📈 데이터 요약 통계"):
    st.write(
        df[["서브제목 길이", views_col]].describe()
    )
