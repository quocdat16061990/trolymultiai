import streamlit as st
import requests
import uuid

# Constants
BEARER_TOKEN = st.secrets.get("BEARER_TOKEN")

# Cấu hình cho 3 trợ lý khác nhau
ASSISTANTS = {
    "hr": {
        "title": "Trợ lý nhân viên",
        "description": "Tra cứu, hỏi đáp quy định nội quy của công ty.",
        "icon": "👥",
        "color": "#4A90E2",
        "webhook_url": st.secrets.get("WEBHOOK_URL_HR")
    },
    "business": {
        "title": "Trợ lý nghiệp vụ",
        "description": "Tra cứu quy trình, biểu mẫu phục vụ công việc.",
        "icon": "📊",
        "color": "#50C878",
        "webhook_url": st.secrets.get("WEBHOOK_URL_BUSINESS")
    },
    "salary": {
        "title": "Trợ lý tra cứu lương",
        "description": "Tra cứu lương, phép năm và các vấn đề liên quan.",
        "icon": "💰",
        "color": "#FF6B6B",
        "webhook_url": st.secrets.get("WEBHOOK_URL_SALARY")
    }
}

def generate_session_id():
    return str(uuid.uuid4())

def send_message_to_llm(session_id, message, webhook_url):
    headers = {
        "Authorization": f"Bearer {BEARER_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "sessionId": session_id,
        "chatInput": message
    }
    try:
        response = requests.post(webhook_url, json=payload, headers=headers)
        response.raise_for_status()
        response_data = response.json()
        print("Response Data:", response_data)  # Debugging line
        output  = response_data.get('output', "Không nhận được phản hồi")        
        return {"json": {"output": output}}
    
    except requests.exceptions.RequestException as e:
        return {"json": {"output": f"Lỗi kết nối: {str(e)}"}}

def display_message(content, is_user=False):
    """Hiển thị tin nhắn"""
    if is_user:
        st.markdown(f'<div class="user-message">👤 {content}</div>', unsafe_allow_html=True)
    else:
        contract = content.get('json', {}).get('output', "")        
        st.markdown(f'<div class="assistant-message">🤖 {contract}</div>', unsafe_allow_html=True)


def show_home_page():
    """Hiển thị trang chủ với 3 trợ lý"""
    # Hiển thị logo
    try:
        col1, col2, col3 = st.columns([3, 2, 3])
        with col2:
            st.image("logo.png", width=150)
    except:
        pass
    
    # Tiêu đề
    try:
        with open("00.xinchao.txt", "r", encoding="utf-8") as file:
            title_content = file.read()
    except:
        title_content = "Chào mừng đến với Trợ lý AI"
    
    st.markdown(f'<div class="main-title">{title_content}</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Chọn trợ lý phù hợp với nhu cầu của bạn</div>', unsafe_allow_html=True)
    
    # Tạo 3 cột cho các trợ lý
    cols = st.columns(3)
    
    for idx, (key, info) in enumerate(ASSISTANTS.items()):
        with cols[idx]:
            if st.button(
                f"{info['icon']}\n\n**{info['title']}**\n\n{info['description']}", 
                key=f"btn_{key}",
                use_container_width=True
            ):
                st.session_state.selected_assistant = key
                st.session_state.messages = []
                st.session_state.session_id = generate_session_id()
                st.rerun()

def show_chat_page():
    """Hiển thị trang chat với trợ lý đã chọn"""
    assistant_type = st.session_state.selected_assistant
    assistant_info = ASSISTANTS[assistant_type]
    
    # Nút Home ở góc trên
    col_home, col_title = st.columns([1, 5])
    with col_home:
        if st.button("🏠", key="home_btn", help="Quay lại trang chủ"):
            st.session_state.selected_assistant = None
            st.rerun()
    
    with col_title:
        st.markdown(f"### {assistant_info['icon']} {assistant_info['title']}")
    
    st.markdown(f"<p style='color: #7F8C8D; text-align: center;'>{assistant_info['description']}</p>", unsafe_allow_html=True)
    st.divider()
    
    # Khởi tạo session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = generate_session_id()

    # Container cho tin nhắn
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.messages:
            display_message(message["content"], message["role"] == "user")

    # Ô nhập liệu
    prompt = st.chat_input(f"Nhập câu hỏi cho {assistant_info['title']}...")
    
    if prompt:
        # Hiển thị câu hỏi NGAY LẬP TỨC
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Hiển thị lại để show câu hỏi
        with chat_container:
            display_message(prompt, is_user=True)
        
        # Hiển thị loading trong khi chờ response
        with chat_container:
            with st.spinner(f"{assistant_info['icon']} Đang xử lý..."):
                response = send_message_to_llm(
                    st.session_state.session_id, 
                    prompt,
                    assistant_info['webhook_url']
                )
        
        # Thêm tin nhắn assistant
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()
def main():
    st.set_page_config(
        page_title="Trợ lý AI", 
        page_icon="🤖", 
        layout="centered",
        initial_sidebar_state="collapsed"
    )
    
    # CSS tối ưu
    st.markdown("""
        <style>
            /* Ẩn menu và footer */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            
            /* Style cho trang chủ */
            .main-title {
                text-align: center;
                font-size: 36px;
                font-weight: bold;
                color: #2C3E50;
                margin: 20px 0 10px 0;
            }
            .subtitle {
                text-align: center;
                font-size: 16px;
                color: #7F8C8D;
                margin-bottom: 40px;
            }
            
            /* Style cho button trên trang chủ */
            div[data-testid="stButton"] > button {
                height: 200px;
                white-space: pre-line;
                background: white;
                border: 2px solid #E8E8E8;
                border-radius: 16px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                transition: all 0.3s ease;
                font-size: 14px;
                padding: 20px;
            }
            div[data-testid="stButton"] > button:hover {
                transform: translateY(-5px);
                box-shadow: 0 8px 12px rgba(0, 0, 0, 0.15);
                border-color: #4A90E2;
                background: #F8F9FA;
            }
            
            /* Style cho tin nhắn */
            .user-message {
                background: #E3F2FD;
                padding: 15px 20px;
                border-radius: 18px;
                margin: 10px 0;
                max-width: 80%;
                margin-left: auto;
                text-align: right;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .assistant-message {
                background: #F5F5F5;
                padding: 15px 20px;
                border-radius: 18px;
                margin: 10px 0;
                max-width: 80%;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .download-link {
                display: inline-block;
                margin: 10px 0;
                padding: 10px 20px;
                background: #4A90E2;
                color: white !important;
                text-decoration: none;
                border-radius: 8px;
                transition: all 0.3s;
            }
            .download-link:hover {
                background: #357ABD;
                transform: translateY(-2px);
            }
            
            /* Tối ưu chat input */
            .stChatInput {
                position: fixed;
                bottom: 0;
                background: white;
                padding: 10px 0;
            }
        </style>
    """, unsafe_allow_html=True)
    
    # Khởi tạo session state
    if "selected_assistant" not in st.session_state:
        st.session_state.selected_assistant = None
    
    # Hiển thị trang tương ứng
    if st.session_state.selected_assistant is None:
        show_home_page()
    else:
        show_chat_page()

if __name__ == "__main__":
    main() 