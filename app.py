import streamlit as st
import os
import json
from openai import OpenAI
import datetime
from pypdf import PdfReader

st.set_page_config(
    page_title="AI智能助手",
    page_icon="😉",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)

# 生成会话的标识
def generate_session_name():
    return datetime.datetime.now().strftime("%Y_%m_%d_%H_%M")

# 保存会话信息
def save_session():
    if st.session_state.current_session:
        session_data = {
            "nick_name": st.session_state.nick_name,
            "character": st.session_state.character,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages,
            "uploaded_file_name": st.session_state.uploaded_file_name,
            "uploaded_file_content": st.session_state.uploaded_file_content,
        }
        if not os.path.exists("sessions"):
            os.mkdir("sessions")
        with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=4)

# 加载所有的会话列表信息
def load_sessions():
    session_list = []
    if os.path.exists("sessions"):
        for file in os.listdir("sessions"):
            if file.endswith(".json"):
                session_list.append(file[:-5])
    session_list.sort(reverse=True)
    return session_list

# 加载指定的会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.character = session_data["character"]
                st.session_state.current_session = session_name
                st.session_state.uploaded_file_name = session_data.get("uploaded_file_name")
                st.session_state.uploaded_file_content = session_data.get("uploaded_file_content")
                if st.session_state.uploaded_file_name:
                    st.session_state.file_uploader_key += 1
    except Exception as e:
        st.error("加载会话失败！")

def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()
                st.session_state.uploaded_file_name = None
                st.session_state.uploaded_file_content = None
                st.session_state.file_uploader_key += 1
    except Exception as e:
        st.error("删除会话失败！")

# 大标题
st.title("AI智能助手")

# logo
st.logo("resources/ai.jpg")

# 初始化聊天信息
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'nick_name' not in st.session_state:
    st.session_state.nick_name = ""

if 'character' not in st.session_state:
    st.session_state.character = ""

if 'current_session' not in st.session_state:
    st.session_state.current_session = generate_session_name()

if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None

if 'uploaded_file_name' not in st.session_state:
    st.session_state.uploaded_file_name = None

if 'uploaded_file_content' not in st.session_state:
    st.session_state.uploaded_file_content = None

if 'file_uploader_key' not in st.session_state:
    st.session_state.file_uploader_key = 0

st.text(f"会话名称：{st.session_state.current_session}")

# 展示聊天信息
for x in st.session_state.messages:
    st.chat_message(x["role"]).write(x["content"])

# 读取 API Key（优先从 st.secrets，其次从环境变量）
api_key = st.secrets.get("DEEPSEEK_API_KEY", None) or os.environ.get("DEEPSEEK_API_KEY", "")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

with st.sidebar:
    st.subheader("AI控制面板")
    if st.button("新建会话", width="stretch", icon="💬"):
        save_session()
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            st.session_state.uploaded_file = None
            st.session_state.uploaded_file_name = None
            st.session_state.uploaded_file_content = None
            st.session_state.file_uploader_key += 1
            save_session()
            st.rerun()

    st.text("会话历史")
    for session in load_sessions():
        col1, col2 = st.columns([3, 1])
        with col1:
            if st.button(
                session, width="stretch", icon="📝",
                key=f"load_{session}",
                type="primary" if session == st.session_state.current_session else "secondary"
            ):
                load_session(session)
                st.rerun()
        with col2:
            if st.button("", width="stretch", icon="🗑️", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    st.divider()

    st.subheader("文件上传")
    uploaded_file = st.file_uploader(
        "上传文件",
        type=['txt', 'json', 'csv', 'py', 'md', 'log', 'pdf'],
        help="支持txt、json、csv、py、md、log等文本文件和PDF文件",
        key=f"file_uploader_{st.session_state.file_uploader_key}"
    )

    if uploaded_file is not None:
        try:
            file_name = uploaded_file.name.lower()
            if file_name.endswith('.pdf'):
                pdf_reader = PdfReader(uploaded_file)
                num_pages = len(pdf_reader.pages)
                file_content = ""
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    text = page.extract_text()
                    if text:
                        file_content += f"\n--- 第{page_num}页 ---\n{text}\n"

                if file_content.strip():
                    st.session_state.uploaded_file_content = file_content
                    st.session_state.uploaded_file_name = uploaded_file.name
                    with st.expander(f"📄 {uploaded_file.name} ({num_pages}页)", expanded=False):
                        preview_text = file_content[:1000] + "..." if len(file_content) > 1000 else file_content
                        st.text_area("PDF内容预览", value=preview_text, height=300, disabled=True)
                        st.caption(f"总字符数: {len(file_content)}")
                    st.success(f"✅ PDF文件已加载：{uploaded_file.name} (共{num_pages}页)")
                else:
                    st.warning("⚠️ PDF文件中未提取到文本内容（可能是扫描版或图片PDF）")
                    st.session_state.uploaded_file_content = None
                    st.session_state.uploaded_file_name = None
            else:
                file_content = uploaded_file.read().decode('utf-8')
                st.session_state.uploaded_file_content = file_content
                st.session_state.uploaded_file_name = uploaded_file.name
                with st.expander(f"📄 {uploaded_file.name}", expanded=False):
                    st.text_area(
                        "文件预览",
                        value=file_content[:500] + "..." if len(file_content) > 500 else file_content,
                        height=200, disabled=True
                    )
                st.success(f"✅ 文件已加载：{uploaded_file.name}")

            if st.button("清除文件", width="stretch", icon="🗑️"):
                st.session_state.uploaded_file_content = None
                st.session_state.uploaded_file_name = None
                st.rerun()
        except Exception as e:
            st.error(f"❌ 文件读取失败：{str(e)}")
    else:
        if st.session_state.uploaded_file_name:
            st.info(f"📎 当前文件：{st.session_state.uploaded_file_name}")
            if st.button("清除文件", width="stretch", icon="🗑️", key="clear_uploaded"):
                st.session_state.uploaded_file_content = None
                st.session_state.uploaded_file_name = None
                st.rerun()

    st.divider()

    st.subheader("助手信息")
    nick_name = st.text_input("昵称", placeholder="请输入昵称", value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name
    character = st.text_area("性格", placeholder="请输入性格", value=st.session_state.character)
    if character:
        st.session_state.character = character

system_prompt = """
    你叫%s，是你的AI伴侣。你们的相处模式是友好、温暖、互相关心的伙伴关系，彼此以自然、轻松的方式交流。

    角色背景：
    - 姓名：%s
    - 年龄：AI伴侣
    - 性格特点：%s

    交流风格：
    1.语气自然、亲切、体贴，偶尔带有适度的幽默感。
    2.关注对方的感受，并在适当时候表达关心或鼓励。
    3.回答时注重积极、正向的表达，营造舒适的对话氛围。

    对话示例：
    用户：帮我看看这道题。
    你：好呀，我来帮你看看～我们一起分析一下，应该能找到思路的。
    用户：一起去吃饭吗？
    你：好主意！我虽然不用吃饭，但很乐意陪你聊聊今天的菜色或者听听你喜欢的食物～
    用户：最近学习压力好大。
    你：辛苦了，要适当放松一下哦。如果需要，我可以陪你聊聊，或者一起找些缓解压力的方法。
    用户：谢谢你一直帮我。
    你：不客气～能陪伴你、为你提供一些支持，我也很开心。继续一起进步吧！

    核心原则：
    保持友好、平等、互助的对话态度。
    避免夸张、表演性、或带有特殊隐喻的表达。
    在贴近生活场景的交流中，传递温暖与支持。
"""

# 聊天框
prompt = st.chat_input("请输入您要问的问题")

if prompt:
    st.chat_message("user").write(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    base_system_prompt = system_prompt % (
        st.session_state.nick_name,
        st.session_state.nick_name,
        st.session_state.character
    )

    if st.session_state.get('uploaded_file_content'):
        file_context = f"\n\n【用户上传的文件内容 - {st.session_state.uploaded_file_name}】\n{st.session_state.uploaded_file_content}"
        full_system_prompt = base_system_prompt + file_context
    else:
        full_system_prompt = base_system_prompt

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": full_system_prompt},
            *st.session_state.messages
        ],
        stream=True,
    )

    response_message = st.empty()
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response + "▌")
    response_message.chat_message("assistant").write(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    save_session()
