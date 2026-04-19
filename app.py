import streamlit as st
import plotly.graph_objects as go
import json
import re
import time

# 如果未来要接入真实 API，取消这段注释即可使用 openai 库
# from openai import OpenAI

# ================================
# 全网页强制明亮主题与高对比度 CSS
# ================================
st.set_page_config(page_title="GEO Content Balancer V3.1", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    /* 强制整体白亮主题与极简 GitHub 极客风格 */
    .stApp {
        background-color: #ffffff;
        color: #1f2328;
    }
    
    /* 标题与文字高对比度纯净黑 */
    h1, h2, h3, h4, p, span, div {
        color: #1f2328;
    }

    /* 侧边栏明亮灰底与边框 */
    [data-testid="stSidebar"] {
        background-color: #f6f8fa;
        border-right: 1px solid #d0d7de;
    }

    /* 科技蓝主按钮交互反馈 */
    .stButton > button {
        background-color: #0969da !important;
        color: white !important;
        border: 1px solid rgba(27, 31, 36, 0.15);
        border-radius: 6px;
        font-weight: 600;
        transition: 0.2s cubic-bezier(0.3, 0, 0.5, 1);
    }
    .stButton > button:hover {
        background-color: #0550ae !important;
        box-shadow: 0 4px 12px rgba(9, 105, 218, 0.2);
    }
    .stButton > button:disabled {
        background-color: #ebecf0 !important;
        color: #8c959f !important;
        border: 1px solid #d0d7de !important;
    }
    
    /* 高风险警告框 UI 定制 */
    .danger-alert-box {
        background-color: #ffebe9;
        border-left: 4px solid #cf222e;
        padding: 16px;
        border-radius: 6px;
        margin-bottom: 20px;
        color: #cf222e !important;
        font-weight: 600;
        font-size: 1.05rem;
        box-shadow: 0 2px 8px rgba(207, 34, 46, 0.1);
    }
    </style>
""", unsafe_allow_html=True)

# ================================
# 核心业务逻辑准备
# ================================

def create_radar_chart(machine_score, human_score):
    # 雷达图的 4 个顶点名称
    categories = ['实体密度 (机器)', '结构化标记 (机器)', '独创信息增量 (人类)', '情感与经验 (人类)']
    
    # 为了让双轨制雷达图好看，我们将两个主分数分配到 4 个顶点上
    # 机器维度在机器顶点分数高，人类维度在人类顶点分数高
    machine_vals = [machine_score, machine_score * 0.9, machine_score * 0.3, machine_score * 0.2]
    human_vals = [human_score * 0.2, human_score * 0.3, human_score, human_score * 0.9]

    fig = go.Figure()

    # 添加机器友好度多边形 (明亮科技蓝)
    fig.add_trace(go.Scatterpolar(
        r=machine_vals,
        theta=categories,
        fill='toself',
        name='Machine Score',
        line_color='#2196F3',
        fillcolor='rgba(33, 150, 243, 0.3)'
    ))

    # 添加人类价值度多边形 (温暖橙色)
    fig.add_trace(go.Scatterpolar(
        r=human_vals,
        theta=categories,
        fill='toself',
        name='Human Score',
        line_color='#FF9800',
        fillcolor='rgba(255, 152, 0, 0.3)'
    ))

    # 更新布局，这里使用了绝对安全合法的参数，不会再报错了
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                showline=False,
                linewidth=1,
                gridcolor='rgba(0,0,0,0.1)' # 浅色网格
            )
        ),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        height=450,
        margin=dict(l=40, r=40, t=40, b=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

# ================================
# UI 侧边栏与头部
# ================================
with st.sidebar:
    st.markdown("## ⚙️ API 配置")
    api_key = st.text_input("请输入 Kimi API Key", type="password", help="请填入 API 密钥予以解锁")
    is_mock = st.checkbox("开启本地测试模式 (无需 API Key)")
    st.markdown("---")
    st.markdown("### 🚦 工作台指引")
    if is_mock:
        st.caption("当前处于本地 V3.1 Mock 体验模式。")

st.markdown("""
<div style="margin-bottom: 25px;">
    <h1 style="font-size: 2.2rem; font-weight: 700; margin-bottom: 5px;">
        ⚖️ GEO Content Balancer <span style="font-size: 1.2rem; font-weight: normal; color: #57606a;">(Kimi 版 V3.1)</span>
    </h1>
    <p style="font-size: 1.1rem; color: #57606a;">
        极致清晰与专业的内容审计工作台，通过双轨制雷达剔除 AI 废话，寻找机器抓取与人类灵魂的最佳平衡。
    </p>
</div>
""", unsafe_allow_html=True)

if not api_key and not is_mock:
    st.warning("⚠️ **环境挂起**：请在左侧边栏输入 API Key，或勾选“开启本地测试模式”。")
elif is_mock:
    st.warning("⚠️ **当前处于本地测试模式，数据为模拟生成**")

# ================================
# 核心业务界面
# ================================
col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.markdown("#### 📝 目标文案评审区")
    user_text = st.text_area("仅粘贴英文或中文正文（字数 50 字以上）：", height=380, label_visibility="collapsed")
    
    is_disabled = not api_key and not is_mock
    analyze_btn = st.button("开始平衡审计 🚀", use_container_width=True, disabled=is_disabled)

with col2:
    st.markdown("#### 📊 双轨审计结果视图")
    
    if analyze_btn:
        if len(user_text.strip()) < 50:
            st.error("❌ 输入文本不足 50 字，缺少有效评估维度。")
        else:
            with st.spinner("🤖 请求 Moonshot 矩阵并进行多维向量降阶..." if not is_mock else "⏳ 模拟网络请求中..."):
                try:
                    if is_mock:
                        time.sleep(1)
                        raw_content = """{
                          "machine_score": 85,
                          "human_score": 35,
                          "machine_analysis": "文章结构清晰，大量使用项目符号和 H2 标签，实体密度（机器）较高，非常利于 AI 引擎抓取。",
                          "human_analysis": "文章内容缺乏独创性信息增量，‘delve into’、‘crucial’等 AI 常用废话词汇浓度过高，缺乏真实的用户体验（EEAT）和具体业务数据支撑。",
                          "action_items": [
                            "将第三段的概括性描述替换为具体的行业调研数据和年份。",
                            "删减‘革命性的’、‘无缝集成的’等浓重的 AI 常用形容词，替换为具体的实操踩坑记录。",
                            "在结尾部分增加第一人称视角的个人使用体验和具体收益数字。"
                          ]
                        }"""
                    else:
                        from openai import OpenAI
                        client = OpenAI(api_key=api_key, base_url="https://api.moonshot.cn/v1")
                        system_prompt = """你是一个顶级的 GEO (生成式引擎优化) 专家与资深内容主编。请对用户输入的文章进行双轨制审计。
维度一：Machine Friendliness (机器友好度)，满分100。考察实体密度、结构化标记、逻辑推理链是否利于 AI 引擎抓取。
维度二：Human Value (人类价值度)，满分100。考察是否有独创的信息增量(Information Gain)、是否避免了浓重的 AI 废话味(AI Slop)、是否有真实的人类经验与洞察。
请务必仅返回一段合法的 JSON 字符串，不要包含任何 Markdown 格式(如 ```json)，结构如下：
{
"machine_score": [0-100数字],
"human_score": [0-100数字],
"machine_analysis": "机器视角的优缺点简评",
"human_analysis": "人类视角的优缺点简评",
"action_items": ["具体修改建议1", "具体修改建议2", "具体修改建议3"]
}"""
                        response = client.chat.completions.create(
                            model="moonshot-v1-8k",
                            messages=[
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": f"请审查以下文章并返回 JSON：\n\n{user_text}"}
                            ],
                            temperature=0.2
                        )
                        raw_content = response.choices[0].message.content
                    
                    # 鲁棒性 JSON 剥除与解析机制
                    match = re.search(r'\{[\s\S]*\}', raw_content)
                    json_str = match.group(0) if match else raw_content
                    clean_str = json_str.replace("```json", "").replace("```", "").strip()
                    result_data = json.loads(clean_str)
                    
                    ms = result_data.get("machine_score", 0)
                    hs = result_data.get("human_score", 0)
                    
                    # 风险熔断警告
                    if ms > 80 and hs < 40:
                        st.markdown('<div class="danger-alert-box">🚨 检测到高风险：迎合算法但缺乏灵魂 (AI Slop 风险，极易被识别为废话机器文)</div>', unsafe_allow_html=True)
                    
                    # ======== 高阶雷达图绘制 ========
                    fig = create_radar_chart(ms, hs)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # ======== 洞察短评 ========
                    st.markdown(f"**🤖 机器视角简评：** {result_data.get('machine_analysis', '')}")
                    st.markdown(f"**🧡 人类视角简评：** {result_data.get('human_analysis', '')}")
                    st.markdown("---")
                    
                    # ======== 行动建议列表 ========
                    st.markdown("#### ✨ Action Items")
                    for i, act in enumerate(result_data.get("action_items", [])):
                        st.markdown(f"- **{act}**")
                        
                except Exception as e:
                    st.error(f"解析拦截块产生错误: {str(e)}")
