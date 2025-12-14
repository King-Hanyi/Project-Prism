import streamlit as st
import streamlit.components.v1 as components
import requests
import json
import re
import random
import io
import base64

# ================= 🎨 UI 设置 (必须放在第一行！) =================
# ⚠️ 修复核心：set_page_config 必须是第一个 st 命令，绝对不能动位置
st.set_page_config(
    page_title="Prism 棱镜计划",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ================= 🔧 配置区 =================
try:
    # 优先读取本地的 .streamlit/secrets.toml
    API_KEY = st.secrets["DIFY_API_KEY"]
except:
    # 如果没读到，抛出错误提示（开源时不应该包含硬编码 Key）
    st.error("❌ 未检测到密钥文件，请在 .streamlit/secrets.toml 中配置 DIFY_API_KEY")
    st.stop()

BASE_URL = "https://api.dify.ai/v1"

# ================= 💉 CSS 样式注入 =================
st.markdown("""
<style>
    .stApp {background-color: #050505; color: #E0E0E0;}
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #1A1A1A; color: #00FFC2; border: 1px solid #333; border-radius: 8px; font-family: "Microsoft YaHei";
    }
    .stButton>button {
        background: linear-gradient(135deg, #00F5A0 0%, #00D9F5 100%);
        color: #000; border: none; height: 50px; font-size: 18px; font-weight: 800; border-radius: 8px;
    }
    .stButton>button:hover {transform: translateY(-2px); box-shadow: 0 5px 20px rgba(0, 245, 160, 0.4);}
    .prism-title {
        font-family: "Microsoft YaHei"; font-size: 3rem; font-weight: 900;
        background: linear-gradient(to right, #00C9FF, #92FE9D);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 0; letter-spacing: 2px;
    }
    .prism-subtitle {
        font-family: "Microsoft YaHei"; color: #888; font-size: 1.1rem;
        margin-top: 5px; margin-bottom: 30px; border-left: 4px solid #00F5A0; padding-left: 12px;
    }
    .loader-box {
        text-align: center; background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 15px; padding: 30px; margin-top: 20px;
    }
    [data-testid="stSidebar"] { background-color: #0A0A0A; border-right: 1px solid #222; }
    #MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ================= 🛠️ 工具函数 =================
def format_latex(text):
    if not text: return ""
    text = text.replace(r'\[', '$$').replace(r'\]', '$$')
    text = text.replace(r'\(', '$').replace(r'\)', '$')
    return text


def format_quiz(text):
    """
    🛠️ 试题排版修复工具
    功能：强制把 A. B. C. D. 选项换行，防止挤在一行
    """
    if not text: return ""
    # 1. 在 A., B., C., D. 前面强制加换行和加粗
    text = re.sub(r'(?:\s|^)([A-D])[\.、]', r'\n\n**\1.** ', text)
    # 2. 在 "解析" 两个字前加强制换行
    text = text.replace("解析：", "\n\n> **🔍 解析：**")
    text = text.replace("答案：", "\n\n**✅ 正确答案：**")
    return text


def extract_mermaid_code(raw_text):
    if not raw_text: return ""
    pattern = r"```mermaid\s+(.*?)\s+```"
    match = re.search(pattern, raw_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return raw_text.replace("```mermaid", "").replace("```", "").strip()


def upload_file_to_dify(file_obj, filename, mime_type):
    url = f"{BASE_URL}/files/upload"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    files = {'file': (filename, file_obj, mime_type)}
    data = {'user': 'streamlit_user'}
    try:
        response = requests.post(url, headers=headers, files=files, data=data, timeout=30)
        if response.status_code == 201: return response.json().get("id")
        return None
    except:
        return None


# 🌟 方案A：JS 交互渲染
def render_mermaid_js(code):
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/mermaid/10.9.0/mermaid.min.js"></script>
    </head>
    <body style="background-color: white; margin: 0; padding: 10px; border-radius: 10px;">
        <div class="mermaid" id="mermaid-graph">
        {code}
        </div>
        <script>
            try {{
                mermaid.initialize({{ startOnLoad: true, securityLevel: 'loose' }});
            }} catch(err) {{
                document.getElementById('mermaid-graph').innerHTML = "JS 加载失败，请切换到静态视图。";
            }}
        </script>
    </body>
    </html>
    """
    components.html(html_code, height=600, scrolling=True)


# 🌟 方案B：静态图片渲染 (高清版)
def render_mermaid_static(code):
    try:
        # 1. Base64 编码
        base64_code = base64.urlsafe_b64encode(code.encode("utf8")).decode("utf8")

        # 2. 构造 URL (关键修改：添加 ?scale=3 参数)
        # scale=3 表示生成 3 倍分辨率的图片，极度清晰
        # bgColor=!white 表示强制白色背景，防止透明背景在暗黑模式下看不清
        url = f"https://mermaid.ink/img/{base64_code}?scale=3&bgColor=!white"

        # 3. 显示图片
        st.image(url, use_column_width=True, caption="高清静态视图 (Mermaid.ink)")
    except Exception as e:
        st.error(f"静态图生成失败: {e}")

# ================= 🖥️ 侧边栏 =================
with st.sidebar:
    st.markdown("### 🎛️ 核心控制台")
    st.markdown("---")
    text_input = st.text_area("输入教材文本 (必填)", height=150, placeholder="在此粘贴教材原文...")
    uploaded_file = st.file_uploader("上传教材文档 (可选)", type=['pdf', 'docx', 'txt'])
    style_input = st.text_input("风格指令", value="幽默风趣的数学老师")
    st.write("")
    run_btn = st.button("🚀 启动棱镜引擎", type="primary")

    st.markdown("---")
    st.markdown("**🎲 课堂工具**")
    if "lucky_num" not in st.session_state: st.session_state.lucky_num = "??"
    c1, c2 = st.columns([2, 1])
    with c1:
        max_student = st.number_input("班级人数", min_value=1, value=40)
    with c2:
        if st.button("点名"): st.session_state.lucky_num = random.randint(1, max_student)
    st.markdown(
        f"<div style='text-align:center; margin-top:10px; border:1px dashed #444; padding:15px; border-radius:10px; background:rgba(255,255,255,0.05);'><div style='color:#888; font-size:12px; margin-bottom:5px;'>幸运同学</div><div style='color:#F2C94C; font-size:36px; font-weight:bold;'>{st.session_state.lucky_num} <span style='font-size:16px;'>号</span></div></div>",
        unsafe_allow_html=True)

# ================= 🖥️ 主界面 =================
col_title, col_logo = st.columns([6, 1])
with col_title:
    st.markdown('<h1 class="prism-title">Prism 棱镜 · 智能教研</h1>', unsafe_allow_html=True)
    st.markdown('<div class="prism-subtitle">多模态自适应备课系统 / AI-Powered Pedagogy Matrix</div>',
                unsafe_allow_html=True)

st.divider()

if "prism_result" not in st.session_state:
    st.session_state.prism_result = None

# ================= 🚀 执行逻辑 =================
if run_btn:
    if not text_input and not uploaded_file:
        st.warning("⚠️ 请至少输入文本或上传一个文件")
    else:
        st.session_state.prism_result = None
        loader_placeholder = st.empty()


        def update_loader(text, subtext="正在调动算力集群..."):
            loader_placeholder.markdown(f"""
            <style>
            @keyframes spin {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
            .quantum-spinner {{ width: 50px; height: 50px; border: 3px solid rgba(0, 255, 194, 0.1); border-left-color: #00FFC2; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto; }}
            </style>
            <div class="loader-box">
                <div class="quantum-spinner"></div>
                <div style="color:#00FFC2; font-family:'Microsoft YaHei'; margin-top:20px; font-weight:bold; font-size:18px;">{text}</div>
                <div style="font-size:12px; color:#888; margin-top:8px;">{subtext}</div>
            </div>
            """, unsafe_allow_html=True)


        update_loader("系统初始化中...", "System Initializing")

        file_id = None
        if uploaded_file:
            update_loader("正在加密上传文档...", "Encrypting Data Stream")
            file_id = upload_file_to_dify(uploaded_file, uploaded_file.name, uploaded_file.type)
            if not file_id:
                loader_placeholder.empty()
                st.error("❌ 严重错误：数据上传失败")
                st.stop()

        inputs = {
            "text_input": text_input,
            "custom_style": style_input,
            "user_file": []
        }

        if file_id:
            inputs["user_file"] = [{"type": "document", "transfer_method": "local_file", "upload_file_id": file_id}]

        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

        try:
            update_loader("正在建立神经连接...", "Waiting for DeepSeek...")
            response = requests.post(
                f"{BASE_URL}/workflows/run",
                headers=headers,
                json={"inputs": inputs, "response_mode": "streaming", "user": "prism_admin"},
                stream=True
            )

            final_outputs = {}
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith('data: '):
                            json_str = decoded_line.replace('data: ', '')
                            try:
                                data = json.loads(json_str)
                                event = data.get('event')
                                if event == 'node_started':
                                    node_title = data.get('data', {}).get('title', 'Processing')
                                    update_loader(f"正在执行：{node_title}", "AI Processing Node...")
                                elif event == 'workflow_finished':
                                    final_outputs = data.get('data', {}).get('outputs', {})
                                    update_loader("正在渲染最终成果...", "Finalizing Render")
                            except:
                                pass

                st.session_state.prism_result = final_outputs
                loader_placeholder.empty()
            else:
                loader_placeholder.empty()
                st.error(f"❌ API 连接失败 ({response.status_code})")

        except Exception as e:
            loader_placeholder.empty()
            st.error(f"💥 系统故障: {e}")

# ================= 📊 结果展示 =================
if st.session_state.prism_result:
    outputs = st.session_state.prism_result
    st.markdown("#### ✅ 生成结果终端")
    tab1, tab2, tab3, tab4 = st.tabs(["📄 定制教案", "🧠 知识导图", "🙋 学生反馈", "📝 随堂测验"])

    with tab1:
        st.markdown(format_latex(outputs.get("lesson_plan", "")))
        st.download_button("📥 导出教案", outputs.get("lesson_plan", ""), "lesson.md")

    with tab2:
        code = extract_mermaid_code(outputs.get("mind_map_code", ""))

        if code:
            # 🌟 双保险显示
            sub1, sub2, sub3 = st.tabs(["🖼️ 静态视图 (推荐)", "⚡ 交互视图", "📝 源码"])

            with sub1:
                st.markdown('<div style="background:white; padding:10px; border-radius:10px;">', unsafe_allow_html=True)
                render_mermaid_static(code)
                st.markdown('</div>', unsafe_allow_html=True)

            with sub2:
                st.info("💡 如果此处空白，请切换到“静态视图”。")
                st.markdown('<div style="background:white; padding:10px; border-radius:10px;">', unsafe_allow_html=True)
                render_mermaid_js(code)
                st.markdown('</div>', unsafe_allow_html=True)

            with sub3:
                st.code(code, language='mermaid')

            st.download_button("📥 导出导图代码", code, "mindmap.txt")
        else:
            st.warning("⚠️ 暂无导图数据。")

    with tab3:
        st.chat_message("user", avatar="🙋").write(outputs.get("review_comment", ""))
        st.download_button("📥 导出反馈", outputs.get("review_comment", ""), "feedback.txt")

    with tab4:
        # 🌟 修复排版
        raw_quiz = outputs.get("quiz_content", "")
        formatted_quiz = format_quiz(raw_quiz)

        st.markdown(format_latex(formatted_quiz))
        st.download_button("📥 导出试卷", formatted_quiz, "quiz.txt")

elif not run_btn:
    st.markdown("""
    <div style="text-align: center; margin-top: 50px; opacity: 0.3;">
        <h1>READY</h1>
        <p>请在左侧输入知识点，开始智能备课</p>
    </div>
    """, unsafe_allow_html=True)