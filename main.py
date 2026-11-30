
import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# 1. 앱 기본 설정
# -----------------------------
st.set_page_config(
    page_title="서브제목 길이별 조회수 분석",
    page_icon="📊",
    layout="wide"
)

st.title("📊 K콘텐츠 서브제목 및 조회수 분석 대시보드")
st.write("서브제목 길이별 조회수 분석 및 상관계수를 제공합니다.")

# -----------------------------
# 2. 데이터 불러오기
# -----------------------------
DATA_URL = "https://raw.githubusercontent.com/아이디/저장소/main/data.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_URL)
    return df

try:
    df = load_data()
except Exception as e:
    st.error("데이터를 불러오지 못했습니다. GitHub CSV 주소를 확인하세요.")
    st.stop()

# -----------------------------
# 3. 데이터 전처리
# -----------------------------
# 아래 열 이름은 CSV에 맞게 수정 가능
SUBTITLE_COL = "서브제목"
VIEWS_COL = "조회수"

if SUBTITLE_COL not in df.columns or VIEWS_COL not in df.columns:
    st.error(
        f"데이터에 '{SUBTITLE_COL}' 또는 '{VIEWS_COL}' 열이 없습니다.\n"
        f"현재 데이터 열: {list(df.columns)}"
    )
    st.stop()

df[SUBTITLE_COL] = df[SUBTITLE_COL].fillna("").astype(str)

df[VIEWS_COL] = pd.to_numeric(
    df[VIEWS_COL].astype(str).str.replace(",", ""),
    errors="coerce"
)

df["서브제목 길이"] = df[SUBTITLE_COL].str.len()

# 결측값 제거
df = df.dropna(subset=["서브제목 길이", VIEWS_COL])

# -----------------------------
# 4. 상단 요약 통계
# -----------------------------
st.divider()

col1, col2, col3 = st.columns(3)

col1.metric("서브제목 있는 행항목 수", f"{len(df):,}개")
col2.metric("평균 서브제목 길이", f"{df['서브제목 길이'].mean():.1f}자")
col3.metric("평균 조회수", f"{df[VIEWS_COL].mean():,.1f}회")

st.divider()

# -----------------------------
# 5. 상관계수 계산
# -----------------------------
r = df["서브제목 길이"].corr(df[VIEWS_COL])

st.subheader("📖 서브제목 길이별 조회수 분석 및 상관계수")
st.caption("[산점도 및 회귀선] 마우스를 올리면 상세 정보를 확인할 수 있습니다.")

# -----------------------------
# 6. 산점도 및 회귀선
# -----------------------------
fig = px.scatter(
    df,
    x="서브제목 길이",
    y=VIEWS_COL,
    trendline="ols",
    title="서브제목 길이별 조회수 및 OLS 회귀선",
    labels={
        "서브제목 길이": "서브제목 길이 (글자 수)",
        VIEWS_COL: "조회수"
    },
    hover_data=[SUBTITLE_COL]
)

fig.update_layout(
    height=600,
    template="plotly_white"
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# 7. 상관계수 표시
# -----------------------------
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📈 상관계수 지표")

    st.metric(
        "서브제목 길이와 조회수 상관계수 (r)",
        f"{r:.4f}"
    )

    if r > 0:
        if r >= 0.7:
            interpretation = "강한 양의 상관관계"
        elif r >= 0.3:
            interpretation = "중간 정도의 양의 상관관계"
        else:
            interpretation = "약한 양의 상관관계"
    elif r < 0:
        if r <= -0.7:
            interpretation = "강한 음의 상관관계"
        elif r <= -0.3:
            interpretation = "중간 정도의 음의 상관관계"
        else:
            interpretation = "약한 음의 상관관계"
    else:
        interpretation = "선형 상관관계가 거의 없음"

    st.info(f"분석 결과: {interpretation}")

    if abs(r) < 0.1:
        st.warning(
            "상관계수가 0에 가까워 "
            "서브제목 길이와 조회수 사이의 "
            "선형 관계가 뚜렷하지 않습니다."
        )

with col2:
    st.markdown("### 💡 상관계수 해석")
    st.write("1에 가까울수록 강한 양의 상관관계")
    st.write("-1에 가까울수록 강한 음의 상관관계")
    st.write("0에 가까울수록 선형 상관관계가 약함")

# -----------------------------
# 8. 원본 데이터 확인
# -----------------------------
with st.expander("원본 데이터 확인"):
    st.dataframe(df, use_container_width=True)
