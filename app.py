# -*- coding: utf-8 -*-
"""实验 4：Streamlit Web 应用 —— GDP 与 PM2.5 数据分析看板。

数据：
  data/gdp.xls             世界银行 WDI 各国 GDP（现价美元），1960-2017
  data/pm25_city_year.xlsx 中国城市 1998-2016 年 PM2.5 年均值

本地运行：
  streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"

MAIN_COUNTRIES = ["中国", "美国", "日本", "印度", "德国"]

st.set_page_config(
    page_title="GDP 与 PM2.5 数据分析看板",
    page_icon="📊",
    layout="wide",
)


# ------------------------------ 数据读取 ------------------------------
@st.cache_data
def load_gdp() -> pd.DataFrame:
    """读取 GDP 表：剔除世界/收入组/地区等聚合体，返回 国家 × 年份 的 GDP（现价美元）。"""
    raw = pd.read_excel(DATA / "gdp.xls", sheet_name="Data", header=3)
    raw = raw.dropna(axis=1, how="all")

    meta = pd.read_excel(DATA / "gdp.xls", sheet_name="Metadata - Countries", header=0)
    meta.columns = ["name", "code", "region", "income"]
    countries = set(meta.loc[meta["income"].notna(), "code"])
    raw = raw[raw["Country Code"].isin(countries)]

    years = [c for c in raw.columns if str(c).strip().isdigit()]
    gdp = raw.set_index("Country Name")[years].apply(pd.to_numeric, errors="coerce")
    gdp.columns = [int(c) for c in gdp.columns]
    return gdp.sort_index()


@st.cache_data
def load_pm25() -> pd.DataFrame:
    """读取 PM2.5 表：城市名按 | 切首段，返回 城市 / 年份 / PM2.5 三列。"""
    pm = pd.read_excel(DATA / "pm25_city_year.xlsx")
    pm = pm.rename(columns={"city": "城市", "year": "年份", "pm2.5": "PM2.5"})
    pm["城市"] = pm["城市"].astype(str).str.split("|").str[0].str.strip()
    return pm[["城市", "年份", "PM2.5"]].dropna()


gdp = load_gdp()
pm = load_pm25()

gdp_years = list(gdp.columns)
pm_years = sorted(pm["年份"].unique().tolist())

# ------------------------------ 页面框架 ------------------------------
st.title("📊 GDP 与 PM2.5 数据分析看板")
st.markdown(
    "本应用基于课程数据做两组交互式分析：**世界主要国家 GDP 走势与排行**、"
    "**中国城市 PM2.5 年度趋势与污染城市排行**。左侧可选择国家、年份与排行数量。"
)

tab_gdp_line, tab_gdp_rank, tab_pm_line, tab_pm_rank, tab_overview = st.tabs(
    ["GDP 走势", "GDP 国家排行", "PM2.5 年度趋势", "PM2.5 城市排行", "概览与结论"]
)

# ------------------------------ GDP 走势 ------------------------------
with tab_gdp_line:
    st.header("主要国家 GDP 走势")
    available = [c for c in MAIN_COUNTRIES if c in gdp.index]
    others = [c for c in gdp.index if c not in MAIN_COUNTRIES]
    default = available
    picked = st.sidebar.multiselect(
        "选择国家（GDP）",
        options=available + others,
        default=default,
        key="gdp_countries",
    )
    y0, y1 = st.sidebar.slider(
        "年份区间（GDP）",
        min_value=min(gdp_years),
        max_value=max(gdp_years),
        value=(1998, 2017),
        key="gdp_year_range",
    )
    years = [y for y in range(y0, y1 + 1) if y in gdp.columns]

    if not picked:
        st.warning("请至少选择一个国家。")
    else:
        line = gdp.loc[picked, years].T / 1e12  # 单位：万亿美元
        line.columns = picked
        st.line_chart(line, height=380, x_label="年份", y_label="GDP（万亿美元）")
        st.subheader("数据明细（万亿美元）")
        st.dataframe(line.round(3), width="stretch")

# ------------------------------ GDP 排行 ------------------------------
with tab_gdp_rank:
    st.header("某一年 GDP 国家排行")
    rank_year = st.sidebar.selectbox(
        "选择年份（GDP 排行）", options=gdp_years, index=gdp_years.index(2017) if 2017 in gdp_years else len(gdp_years) - 1
    )
    top_n = st.sidebar.slider("排行数量（GDP）", 5, 20, 10, key="gdp_topn")

    series = gdp[rank_year].dropna().sort_values(ascending=False).head(top_n) / 1e12
    if series.empty:
        st.warning("该年份暂无可用数据。")
    else:
        bar_df = series.rename("gdp").reset_index()
        bar_df.columns = ["国家", "gdp"]
        st.bar_chart(bar_df.sort_values("gdp"), x="国家", y="gdp", height=380,
                     y_label="GDP（万亿美元）")
        rank_df = pd.DataFrame({"国家": series.index, "GDP（万亿美元）": series.values.round(3)})
        rank_df.insert(0, "排名", range(1, len(rank_df) + 1))
        st.dataframe(rank_df.reset_index(drop=True), width="stretch", hide_index=True)

# ------------------------------ PM2.5 年度趋势 ------------------------------
with tab_pm_line:
    st.header("全国城市 PM2.5 年度趋势")
    yearly = pm.groupby("年份")["PM2.5"].mean()
    c1, c2, c3 = st.columns(3)
    c1.metric("多年平均 PM2.5", f"{yearly.mean():.2f} μg/m³")
    c2.metric("最高年份", f"{yearly.idxmax()} 年 · {yearly.max():.2f}")
    c3.metric("最低年份", f"{yearly.idxmin()} 年 · {yearly.min():.2f}")
    yearly_df = yearly.rename("pm25").reset_index()
    st.line_chart(yearly_df, x="年份", y="pm25", height=380,
                  x_label="年份", y_label="PM2.5（μg/m³）")

# ------------------------------ PM2.5 城市排行 ------------------------------
with tab_pm_rank:
    st.header("某年 PM2.5 污染最重城市")
    pm_year = st.sidebar.selectbox(
        "选择年份（PM2.5 排行）", options=pm_years, index=pm_years.index(2016) if 2016 in pm_years else len(pm_years) - 1
    )
    pm_topn = st.sidebar.slider("排行数量（PM2.5）", 5, 20, 10, key="pm_topn")

    worst = pm[pm["年份"] == pm_year].nlargest(pm_topn, "PM2.5")
    if worst.empty:
        st.warning("该年份暂无可用数据。")
    else:
        bar_df = worst.set_index("城市")["PM2.5"].sort_values().rename("pm25").reset_index()
        bar_df.columns = ["城市", "pm25"]
        st.bar_chart(bar_df, x="城市", y="pm25", height=380,
                     y_label="PM2.5（μg/m³）")
        w_df = worst[["城市", "PM2.5"]].copy()
        w_df["PM2.5"] = w_df["PM2.5"].round(2)
        w_df.insert(0, "排名", range(1, len(w_df) + 1))
        st.dataframe(w_df.reset_index(drop=True), width="stretch", hide_index=True)

# ------------------------------ 概览与结论 ------------------------------
with tab_overview:
    st.header("数据概览与结论")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("GDP 国家数", f"{gdp.shape[0]}")
    m2.metric("GDP 年份范围", f"{min(gdp_years)}-{max(gdp_years)}")
    m3.metric("PM2.5 城市数", f"{pm['城市'].nunique()}")
    m4.metric("PM2.5 记录数", f"{len(pm)}")

    st.subheader("主要国家 GDP 年均增速（1998-2017）")
    rows = []
    for name in MAIN_COUNTRIES:
        if name in gdp.index and 1998 in gdp.columns and 2017 in gdp.columns:
            first, last = gdp.loc[name, 1998], gdp.loc[name, 2017]
            if pd.notna(first) and pd.notna(last) and first > 0:
                cagr = (last / first) ** (1 / (2017 - 1998)) - 1
                rows.append((name, first / 1e12, last / 1e12, cagr))
    growth = pd.DataFrame(rows, columns=["国家", "1998 年（万亿美元）", "2017 年（万亿美元）", "年均增速"])
    growth["1998 年（万亿美元）"] = growth["1998 年（万亿美元）"].round(3)
    growth["2017 年（万亿美元）"] = growth["2017 年（万亿美元）"].round(3)
    growth["年均增速"] = growth["年均增速"].map(lambda x: f"{x:.1%}")
    st.dataframe(growth, width="stretch", hide_index=True)

    st.subheader("分析结论")
    st.markdown(
        "- **GDP**：剔除世界、收入组、地区等聚合体后，保留真实国家；1998-2017 年中国、印度增长较快，"
        "2017 年 GDP 前十中以发达国家为主，发展中国家主要为中国与印度。\n"
        "- **PM2.5**：数据为中国城市 1998-2016 年的平衡面板；可在「PM2.5 城市排行」查看指定年份污染最重的城市。\n"
        "- **两张表不能直接合并**：GDP 表以国家为主体，PM2.5 表以中国城市为主体，既无共同主键，"
        "也没有城市级 GDP 数据，因此只能分别分析。"
    )

    with st.expander("查看 PM2.5 原始数据预览"):
        st.dataframe(pm.head(200), width="stretch", hide_index=True)
