
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os

# =====================================
# 1. 기본 설정
# =====================================
st.set_page_config(
    page_title="K콘텐츠 서브제목 분석",
    page_icon="📊",
    layout="wide"
)

st.title("📊 K콘텐츠 서브제목 및 연관 분석 대시보드")
st.write(
    "서브제목 길이별 조회수 분석과 회귀선, "
    "상관계수를 제공합니다."
)

# =====================================
# 2. 데이터 불러오기
# =====================================
@st.cache_data
def load_data():
    # main.py와 같은 폴더에 있는 data.csv 자동 불러오기
    return pd.read_csv("data.csv", encoding="utf-8-sig")

st.sidebar.header("📂 데이터")

if os.path.exists("data.csv"):
    try:
        df = load_data()
        st.sidebar.success("GitHub 데이터 자동 연결 완료")
    except Exception as e:
        st.error(f"CSV 파일을 읽을 수 없습니다: {e}")
        st.stop()
else:
    uploaded_file = st.sidebar.file_uploader(
        "CSV 파일 업로드",
        type=["csv"]
    )

    if uploaded_file is None:
        st.warning(
            "GitHub 저장소에 data.csv 파일을 "
            "main.py와 함께 올려주세요."
        )
        st.stop()

    try:
        df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
    except Exception as e:
        st.error(f"CSV 파일을 읽을 수 없습니다: {e}")
        st.stop()

# =====================================
# 3. 열 이름 찾기
# =====================================
def find_column(candidates, columns):
    for candidate in candidates:
        if candidate in columns:
            return candidate
    return None

subtitle_candidates = [
    "서브제목", "서브 제목", "subtitle", "sub_title"
]

views_candidates = [
    "조회수", "조회 수", "조회수(회)", "views", "view_count"
]

subtitle_col = find_column(subtitle_candidates, df.columns)
views_col = find_column(views_candidates, df.columns)

# 자동으로 열을 찾지 못하면 직접 선택
if subtitle_col is None or views_col is None:
    st.warning("자동으로 열 이름을 찾지 못했습니다.")

    col1, col2 = st.columns(2)

    with col1:
        subtitle_col = st.selectbox(
            "서브제목 열 선택",
            df.columns
        )

    with col2:
        views_col = st.selectbox(
            "조회수 열 선택",
            df.columns
        )

# =====================================
# 4. 데이터 전처리
# =====================================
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
    st.error("분석할 데이터가 2개 이상 필요합니다.")
    st.stop()

# =====================================
# 5. 요약 통계
# =====================================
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

# =====================================
# 6. 상관계수 및 회귀분석
# =====================================
x = df["서브제목 길이"]
y = df[views_col]

r = x.corr(y)

# 최소제곱법 회귀선 계산
if x.nunique() >= 2:
    slope, intercept = np.polyfit(x, y, 1)
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = slope * x_line + intercept
else:
    slope = None

# =====================================
# 7. 산점도
# =====================================
st.subheader("📖 서브제목 길이별 조회수 분석 및 상관계수")
st.caption(
    "[산점도 및 회귀선] 점에 마우스를 올리면 "
    "서브제목과 조회수를 확인할 수 있습니다."
)

left, right = st.columns([2, 1])

with left:
    fig = go.Figure()

    # 산점도
    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="markers",
        name="콘텐츠",
        text=df[subtitle_col],
        marker=dict(
            color="purple",
            size=9,
            opacity=0.85
        ),
        hovertemplate=
        "<b>%{text}</b><br>" +
        "서브제목 길이: %{x}자<br>" +
        "조회수: %{y:,.0f}회" +
        "<extra></extra>"
    ))

    # 회귀선
    if slope is not None:
        fig.add_trace(go.Scatter(
            x=x_line,
            y=y_line,
            mode="lines",
            name="OLS 회귀선",
            line=dict(
                color="purple",
                width=2
            )
        ))

    fig.update_layout(
        title="서브제목 길이별 조회수 OLS 회귀선",
        xaxis_title="서브제목 길이 (글자수)",
        yaxis_title="조회수",
        height=500,
        template="plotly_white",
        hovermode="closest"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:
    st.markdown("### 📊 상관계수 지표")

    st.metric(
        "제목 길이와 조회수 상관계수 (r)",
        f"{r:.4f}" if pd.notna(r) else "계산 불가"
    )

    if pd.isna(r):
        st.warning("상관계수를 계산할 수 없습니다.")

    elif abs(r) < 0.1:
        st.info(
            "💡 상관계수가 0에 가까워 "
            "제목 길이와 조회수 간의 "
            "선형 관계가 뚜렷하지 않습니다."
        )

    elif r >= 0:
        st.success(
            "양의 상관관계가 있습니다. "
            "제목 길이가 길수록 조회수가 높아지는 경향입니다."
        )

    else:
        st.info(
            "음의 상관관계가 있습니다. "
            "제목 길이가 길수록 조회수가 낮아지는 경향입니다."
        )

    st.markdown("### 💡 상관계수 해석")
    st.write("1에 가까울수록 강한 양의 상관관계")
    st.write("-1에 가까울수록 강한 음의 상관관계")
    st.write("0에 가까울수록 약한 선형 상관관계")

    if slope is not None:
        st.markdown("### 📈 회귀선 기울기")
        st.write(f"{slope:.2f}")

# =====================================
# 8. 데이터 상세 확인
# =====================================
st.divider()

with st.expander("📋 원본 데이터 확인"):
    st.dataframe(df, use_container_width=True)

with st.expander("📈 요약 통계 확인"):
    st.dataframe(
        df[["서브제목 길이", views_col]].describe(),
        use_container_width=True
    )
