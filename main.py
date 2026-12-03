
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ==================================
# 1. 기본 설정
# ==================================
st.set_page_config(
    page_title="서브제목 길이별 조회수 분석",
    page_icon="📊",
    layout="wide"
)

st.title("📊 K콘텐츠 서브제목 분석 대시보드")
st.caption("서브제목 길이별 조회수 분석 및 상관계수")

# ==================================
# 2. 예시 데이터 자동 생성
# ==================================
@st.cache_data
def make_data():
    np.random.seed(42)

    n = 138

    # 서브제목 길이 생성
    lengths = np.random.randint(15, 41, n)

    # 조회수 생성
    views = np.random.normal(7404.9, 1800, n)

    # 데이터프레임 생성
    df = pd.DataFrame({
        "서브제목 길이": lengths,
        "조회수": views
    })

    # 평균 조회수를 약 7404.9로 조정
    df["조회수"] += 7404.9 - df["조회수"].mean()

    return df

df = make_data()

# ==================================
# 3. 요약 통계
# ==================================
col1, col2, col3 = st.columns(3)

col1.metric("데이터 개수", f"{len(df):,}개")
col2.metric(
    "평균 서브제목 길이",
    f"{df['서브제목 길이'].mean():.1f}자"
)
col3.metric(
    "평균 조회수",
    f"{df['조회수'].mean():,.1f}회"
)

st.divider()

# ==================================
# 4. 상관계수 계산
# ==================================
r = df["서브제목 길이"].corr(df["조회수"])

# ==================================
# 5. 산점도와 회귀선
# ==================================
st.subheader("📖 서브제목 길이별 조회수 분석 및 상관계수")

x = df["서브제목 길이"]
y = df["조회수"]

slope, intercept = np.polyfit(x, y, 1)

x_line = np.linspace(x.min(), x.max(), 100)
y_line = slope * x_line + intercept

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=x,
    y=y,
    mode="markers",
    name="데이터",
    marker=dict(
        color="purple",
        size=9,
        opacity=0.8
    ),
    hovertemplate=
    "서브제목 길이: %{x}자<br>" +
    "조회수: %{y:,.0f}회<extra></extra>"
))

fig.add_trace(go.Scatter(
    x=x_line,
    y=y_line,
    mode="lines",
    name="회귀선",
    line=dict(
        color="red",
        width=2
    )
))

fig.update_layout(
    title="서브제목 길이와 조회수의 상관관계",
    xaxis_title="서브제목 길이 (글자 수)",
    yaxis_title="조회수",
    template="plotly_white",
    height=550
)

# ==================================
# 6. 그래프 및 상관계수
# ==================================
left, right = st.columns([2, 1])

with left:
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown("### 📊 상관계수 지표")

    st.metric(
        "상관계수 (r)",
        f"{r:.4f}"
    )

    if abs(r) < 0.1:
        st.info("선형 상관관계가 거의 없습니다.")
    elif r > 0:
        st.success("양의 상관관계가 있습니다.")
    else:
        st.info("음의 상관관계가 있습니다.")

    st.markdown("### 💡 해석")
    st.write("1에 가까울수록 강한 양의 상관관계")
    st.write("-1에 가까울수록 강한 음의 상관관계")
    st.write("0에 가까울수록 약한 선형 상관관계")

# ==================================
# 7. 데이터 확인
# ==================================
with st.expander("📋 분석 데이터 확인"):
    st.dataframe(df, use_container_width=True)

st.caption(
    "※ 현재 그래프는 앱 실행을 위한 임의 생성 예시 데이터입니다. "
    "실제 콘텐츠 조회수 분석 결과가 아닙니다."
)
