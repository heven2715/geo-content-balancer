# GEO Content Balancer (AI 搜索内容价值平衡器)

这是一个专为 AI 搜索时代 (Generative Engine Optimization) 设计的内容审计工具。

## 🎯 核心逻辑：双轨制审计
* **Machine Friendliness (机器友好度)**：评估文章的实体密度、Markdown 结构化，确保利于 AI 引擎抓取。
* **Human Value (人类价值度)**：评估信息增量与情感经验，严防套路化的 AI 垃圾内容 (AI Slop)。

## 🛠️ 技术栈
Python | Streamlit | Plotly | Moonshot(Kimi) API

## 🚀 如何在本地运行
1. 安装依赖：`pip install -r requirements.txt`
2. 运行应用：`streamlit run app.py`
3. 输入 Kimi API Key 即可使用（支持无 Key 的本地 Mock 测试模式）。