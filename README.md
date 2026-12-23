# GDP 与 PM2.5 数据分析看板（Streamlit Web 应用）

实验 4：使用 Streamlit 构建 Web 应用，并通过 GitHub 部署到 Streamlit Community Cloud，
最终得到形如 `https://<你的用户名>-<仓库名>.streamlit.app` 的公开域名。

## 功能

- **GDP 走势**：多选国家，按年份区间查看主要国家 GDP（现价美元，单位：万亿美元）折线走势。
- **GDP 国家排行**：选择年份与排行数量，查看 GDP 前十（或前 N）国家条形图。
- **PM2.5 年度趋势**：全国城市年均 PM2.5 走势，展示多年平均、最高/最低年份。
- **PM2.5 城市排行**：选择年份与排行数量，查看污染最重的 N 个城市。
- **概览与结论**：数据规模指标、主要国家 GDP 年均增速表，以及分析结论。

## 目录结构

```
streamlit_gdp_pm25/
├── app.py                 # Streamlit 应用入口
├── requirements.txt        # 部署所需 Python 依赖
├── .gitignore
├── .streamlit/
│   └── config.toml        # 主题配置
└── data/
    ├── gdp.xls            # 世界银行 WDI 各国 GDP（现价美元）
    └── pm25_city_year.xlsx  # 中国城市 1998-2016 年 PM2.5 年均值
```

## 本地运行

```bash
# 1. 进入项目目录
cd streamlit_gdp_pm25

# 2.（可选）创建虚拟环境
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 启动应用
streamlit run app.py
```

启动后浏览器自动打开 `http://localhost:8501`。

## 部署到 Streamlit Community Cloud

> 前提：需要一个 GitHub 账号，并能正常访问 GitHub。

### 1. 上传代码到 GitHub 仓库

1. 在 GitHub 上新建一个**公开（Public）**仓库，例如 `streamlit-gdp-pm25`。
2. 把本目录下的全部文件（`app.py`、`requirements.txt`、`data/`、`.streamlit/` 等）
   上传到仓库根目录（`app.py` 必须在仓库根目录）。

命令行方式（在本目录执行）：

```bash
git init
git add .
git commit -m "feat: streamlit gdp pm25 dashboard"
git branch -M main
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
```

### 2. 关联 Streamlit Community Cloud 并部署

1. 打开 <https://share.streamlit.io/>，用 GitHub 账号登录授权。
2. 点击 **New app**（或「Deploy an app」）。
3. 选择刚才的 GitHub 仓库：
   - **Repository**：`<你的用户名>/<仓库名>`
   - **Branch**：`main`
   - **Main file path**：`app.py`
4. 点击 **Deploy**，等待云端安装依赖并构建（首次约 1-3 分钟）。
5. 部署成功后，页面会给出公开域名，例如：
   `https://<你的用户名>-<仓库名>.streamlit.app`

### 3. 提交到 EduCoder

把部署成功后的 `.streamlit.app` 域名，粘贴到 EduCoder 实验 4 的提交内容框中提交即可。

## 说明

- 应用不依赖本地 matplotlib 绘图，图表均使用 Streamlit 原生图表组件，云端可直接渲染中文。
- `requirements.txt` 已列出云端构建所需的全部依赖；新增第三方库时记得在此补充。
- 若云端构建报错，优先在 Cloud 部署日志中查看缺失的依赖或读取文件路径问题。
