import streamlit as st
import json
from google import genai

# Cấu hình trang web rộng rãi
st.set_page_config(page_title="Hệ Thống Đánh Giá Năng Lực Toàn Diện A-Z", page_icon="🏆", layout="centered")

# Nhập API Key ở thanh menu bên trái (Giữ nguyên phần bảo mật)
st.sidebar.title("Cấu hình hệ thống")
api_key = st.sidebar.text_input("Nhập Gemini API Key:", type="password", help="Lấy key miễn phí tại Google AI Studio")

# Khởi tạo Client AI
client = None
if api_key:
    client = genai.Client(api_key=api_key)
else:
    st.sidebar.warning("🔑 Cài đặt AI: Hãy dán API Key vào đây để kích hoạt các tính năng thông minh.")

# Danh mục chuẩn 26 chỉ số từ A đến Z
INDICATORS = {
    "A": "Adaptability", "B": "Body", "C": "Creativity", "D": "Digital",
    "E": "Emotional", "F": "Financial", "G": "Gold", "H": "Happiness",
    "I": "Intelligence", "J": "Judgment", "K": "Kindness", "L": "Leadership",
    "M": "Moral", "N": "Network", "O": "Organization", "P": "Passion",
    "Q": "Quantum", "R": "Resilience", "S": "Spiritual", "T": "Tech",
    "U": "Understanding", "V": "Vision", "W": "Willpower", "X": "Xenophilia",
    "Y": "Youthfulness", "Z": "Zeal"
}

# Khởi tạo bộ nhớ cơ sở dữ liệu tạm (Lưu cấu hình thủ công)
if 'custom_db' not in st.session_state:
    st.session_state.custom_db = {}
if 'selected_key' not in st.session_state:
    st.session_state.selected_key = None
if 'current_step' not in st.session_state:
    st.session_state.current_step = 1
if 'active_intro' not in st.session_state:
    st.session_state.active_intro = ""
if 'active_questions' not in st.session_state:
    st.session_state.active_questions = []
if 'active_advice' not in st.session_state:
    st.session_state.active_advice = ""
if 'app_mode' not in st.session_state:
    st.session_state.app_mode = "🤖 Chế độ AI Tự Động"

# Hàm gọi AI thông minh
def generate_ai_content(prompt, json_mode=False):
    if not client:
        return None
    try:
        gen_config = {"temperature": 0.7}
        if json_mode:
            gen_config["response_mime_type"] = "application/json"
        interaction = client.interactions.create(
            model='gemini-2.5-flash',
            input=prompt,
            generation_config=gen_config
        )
        return interaction.output_text
    except Exception as e:
        st.error(f"Lỗi kết nối API: {e}")
        return None

# ==========================================================
# GIAO DIỆN CHÍNH: LƯỚI 26 Ô VÀ CHỌN CHẾ ĐỘ NGAY TRÊN ĐẦU
# ==========================================================
if st.session_state.selected_key is None:
    st.title("🏆 Trung Tâm Đánh Giá Toàn Diện 26 Chỉ Số Năng Lực")
    
    # ĐƯA LỰA CHỌN CHẾ ĐỘ RA CHÍNH GIỮA MÀN HÌNH ĐẦU TRANG
    st.write("### ⚙️ Hãy chọn Chế độ vận hành hệ thống:")
    mode_selection = st.radio(
        "Chọn cách thức hoạt động của ứng dụng:",
        options=["🤖 Chế độ AI Tự Động (Hệ thống tự tạo ngẫu nhiên)", "✍️ Chế độ Tự Thiết Lập (Tùy chỉnh thông tin & Lưu lại cá nhân)"],
        label_visibility="collapsed"
    )
    st.session_state.app_mode = mode_selection
    st.write("---")
    
    st.write("👉 **Bước tiếp theo:** Hãy chọn một ô năng lực bên dưới để bắt đầu:")
    st.write("")

    # Sắp xếp lưới 26 ô chữ cái tiếng Anh đầy đủ tên
    num_columns = 2
    keys_list = list(INDICATORS.keys())
    
    for row_idx in range(0, len(keys_list), num_columns):
        cols = st.columns(num_columns)
        for col_idx in range(num_columns):
            item_idx = row_idx + col_idx
            if item_idx < len(keys_list):
                key = keys_list[item_idx]
                english_name = INDICATORS[key]
                button_label = f"✨ Chỉ Số {key} ({english_name})"
                
                with cols[col_idx]:
                    if st.button(button_label, use_container_width=True, key=f"grid_btn_{key}"):
                        st.session_state.selected_key = key
                        st.session_state.current_step = 1 
                        
                        # Thiết lập cấu trúc dữ liệu nền cho chế độ Thủ công nếu chưa tồn tại
                        if key not in st.session_state.custom_db:
                            st.session_state.custom_db[key] = {
                                "intro": f"### Tổng quan Chỉ Số {key} ({english_name})\n[Nội dung trống, bạn có thể tự nhập lý thuyết hoặc bấm nút nạp thông tin từ AI ở dưới...]",
                                "questions": [
                                    {"question": f"Tình huống giả định mẫu số 1 của chỉ số {key}...", "options": {"1": "Mức xử lý kém (1đ)", "3": "Mức xử lý bình thường (3đ)", "5": "Mức xử lý xuất sắc (5đ)"}}
                                ]
                            }
                        
                        # Điều phối dữ liệu hiển thị theo chế độ
                        if "AI Tự Động" in st.session_state.app_mode:
                            st.session_state.active_intro = ""    
                            st.session_state.active_questions = []
                        else:
                            st.session_state.active_intro = st.session_state.custom_db[key]["intro"]
                            st.session_state.active_questions = st.session_state.custom_db[key]["questions"]
                        
                        st.session_state.active_advice = ""
                        st.rerun()

# ==========================================================
# GIAO DIỆN CON KHI ĐÃ BẤM VÀO MỘT Ô CHỈ SỐ NĂNG LỰC
# ==========================================================
else:
    current_key = st.session_state.selected_key
    current_name = INDICATORS[current_key]
    is_ai_mode = "AI Tự Động" in st.session_state.app_mode
    
    st.title(f"📊 Phân Tích: Chỉ Số {current_key} ({current_name})")
    st.caption(f"Chế độ hiện tại được chọn từ màn hình chính: **{st.session_state.app_mode}**")
    
    if st.button("⬅️ Quay lại Danh Mục 26 Chỉ Số"):
        st.session_state.selected_key = None
        st.rerun()
        
    st.write("---")

    # ------------------------------------------------------
    # BƯỚC 1: TỔNG QUAN & BIỂU HIỆN
    # ------------------------------------------------------
    if st.session_state.current_step == 1:
        st.header(f"📘 Bước 1: Tổng Quan & Biểu Hiện Của {current_key} Index")
        
        # Gọi AI tự động sinh bài viết nếu chọn chế độ AI
        if is_ai_mode and not st.session_state.active_intro:
            st.toast("AI đang biên soạn nội dung...")
            prompt = f"Viết một bài tổng quan ngắn gọn về chỉ số {current_key} đại diện cho năng lực {current_name}. Bao gồm: 1. Định nghĩa khoa học. 2. Tầm quan trọng. 3. Ba biểu hiện của người điểm cao và ba biểu hiện của người điểm thấp. Định dạng Markdown rõ ràng."
            st.session_state.active_intro = generate_ai_content(prompt)
        
        # Hiển thị và Sửa đổi
        if is_ai_mode:
            if st.session_state.active_intro:
                st.markdown(st.session_state.active_intro)
            else:
                st.info("Hãy nhập API Key ở menu ẩn bên trái để kích hoạt AI tạo thông tin tự động.")
        else:
            # Chế độ thủ công: Cho sửa và cho phép lấy nội dung gợi ý từ AI
            if st.button("🔄 Lấy gợi ý mẫu từ AI nạp vào ô sửa đổi"):
                if client:
                    st.toast("AI đang tải dữ liệu gợi ý...")
                    prompt = f"Viết bài tổng quan ngắn gọn, chuẩn hóa về năng lực {current_name} để người dùng chỉnh sửa. Gồm định nghĩa và biểu hiện."
                    st.session_state.active_intro = generate_ai_content(prompt)
                else:
                    st.error("Bạn chưa kết nối API Key ở thanh sidebar bên trái nên không thể lấy gợi ý từ AI.")
            
            edited_intro = st.text_area("✍️ Bạn có thể tự do chỉnh sửa nội dung lý thuyết tổng quan tại đây:", value=st.session_state.active_intro, height=250)
            if st.button("💾 Lưu lại thay đổi"):
                st.session_state.active_intro = edited_intro
                st.session_state.custom_db[current_key]["intro"] = edited_intro
                st.success("Đã lưu nội dung tổng quan thành công vào hệ thống dữ liệu cá nhân!")
                st.rerun()
                
        st.write("---")
        if st.button("👉 Tiếp tục: Chuyển sang làm bài tập trắc nghiệm", type="primary", use_container_width=True):
            st.session_state.current_step = 2
            st.rerun()

    # ------------------------------------------------------
    # BƯỚC 2: BÀI TẬP TRẮC NGHIỆM TÍNH ĐIỂM
    # ------------------------------------------------------
    elif st.session_state.current_step == 2:
        st.header(f"📝 Bước 2: Bài Đánh Giá Trắc Nghiệm {current_key} Index")
        st.write("Hãy chọn câu trả lời phản ánh đúng nhất xu hướng hành vi thực tế của bạn:")
        
        # Gọi AI tự động sinh câu hỏi nếu chọn chế độ AI
        if is_ai_mode and not st.session_state.active_questions:
            st.toast("AI đang thiết lập bộ đề...")
            prompt = f"""
            Tạo 3 câu hỏi trắc nghiệm tình huống thực tế khác nhau để đo lường chỉ số {current_key} ({current_name}). 
            Trả về cấu trúc JSON chính xác là một danh sách các đối tượng, mỗi đối tượng gồm:
            {{"question": "Nội dung tình huống...", "options": {{"1": "Phương án xử lý ứng với 1đ", "2": "Phương án xử lý ứng với 2đ", "3": "Phương án xử lý ứng với 3đ", "4": "Phương án xử lý ứng với 4đ", "5": "Phương án xử lý ứng với 5đ"}}}}
            Lưu ý: Chỉ trả về chuỗi văn bản JSON hợp lệ, tuyệt đối không kèm ký tự markdown.
            """
            raw_json = generate_ai_content(prompt, json_mode=True)
            if raw_json:
                try: st.session_state.active_questions = json.loads(raw_json)
                except: st.error("Không bốc tách được dữ liệu JSON từ AI. Vui lòng thử lại.")

        if st.session_state.active_questions:
            # Giao diện sửa câu hỏi cho chế độ thủ công
