import streamlit as st
import json
from google import genai

# Cấu hình trang web rộng rãi
st.set_page_config(page_title="Hệ Thống Đánh Giá Năng Lực 26 Chỉ Số", page_icon="🏆", layout="centered")

# Nhập API Key ở thanh menu bên trái
st.sidebar.title("Cấu hình hệ thống")
api_key = st.sidebar.text_input("Nhập Gemini API Key:", type="password", help="Lấy key miễn phí tại Google AI Studio")

# Chọn chế độ vận hành cho toàn bộ ứng dụng
app_mode = st.sidebar.radio(
    "Chế độ vận hành của Ứng dụng:",
    options=["AI Tự Động (Real-time)", "Tự Thiết Lập (Tùy chỉnh & Lưu lại)"],
    help="Chế độ AI sẽ tự tạo dữ liệu động. Chế độ Tự thiết lập cho phép bạn chỉnh sửa nội dung theo ý muốn cá nhân."
)

# Khởi tạo Client AI
client = None
if api_key and app_mode == "AI Tự Động (Real-time)":
    client = genai.Client(api_key=api_key)
elif app_mode == "AI Tự Động (Real-time)":
    st.sidebar.warning("🔑 Vui lòng nhập API Key để kích hoạt chế độ AI tự động!")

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

# Khởi tạo bộ nhớ cơ sở dữ liệu tạm cho ứng dụng (Dùng để lưu cấu hình thủ công)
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

# Hàm gọi AI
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
# MÀN HÌNH LƯỚI CHÍNH (Nếu chưa chọn ô nào)
# ==========================================================
if st.session_state.selected_key is None:
    st.title("🏆 Trung Tâm Đánh Giá Toàn Diện 26 Chỉ Số Năng Lực")
    st.write(f"**Chế độ hiện tại:** `{app_mode}`")
    st.write("Chọn một chỉ số bên dưới để xem thông tin lý thuyết và làm bài trắc nghiệm tính điểm:")
    st.write("")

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
                        
                        # Chuẩn bị nạp dữ liệu dựa theo chế độ được chọn
                        if app_mode == "AI Tự Động (Real-time)":
                            st.session_state.active_intro = ""    
                            st.session_state.active_questions = []
                            st.session_state.active_advice = ""
                        else:
                            # Chế độ thủ công: Đọc từ database lưu trữ cá nhân hoặc tạo cấu trúc rỗng
                            if key not in st.session_state.custom_db:
                                st.session_state.custom_db[key] = {
                                    "intro": f"### Định nghĩa Chỉ Số {key} ({english_name})\n[Vui lòng nhập định nghĩa cá nhân của bạn tại đây...]",
                                    "questions": [
                                        {"question": f"Tình huống mẫu 1 cho chỉ số {key}...", "options": {"1": "Phương án tệ (1đ)", "3": "Phương án trung bình (3đ)", "5": "Phương án xuất sắc (5đ)"}},
                                        {"question": f"Tình huống mẫu 2 cho chỉ số {key}...", "options": {"1": "Phương án tệ (1đ)", "3": "Phương án trung bình (3đ)", "5": "Phương án xuất sắc (5đ)"}}
                                    ]
                                }
                            st.session_state.active_intro = st.session_state.custom_db[key]["intro"]
                            st.session_state.active_questions = st.session_state.custom_db[key]["questions"]
                            st.session_state.active_advice = ""
                        st.rerun()

# ==========================================================
# GIAO DIỆN CON KHI ĐÃ CHỌN MỘT CHỮ CÁI CHỈ SỐ
# ==========================================================
else:
    current_key = st.session_state.selected_key
    current_name = INDICATORS[current_key]
    
    st.title(f"📊 Phân Tích Chỉ Số: {current_key} ({current_name})")
    st.caption(f"Đang vận hành ở chế độ: **{app_mode}**")
    
    if st.button("⬅️ Quay lại Danh Mục 26 Chỉ Số"):
        st.session_state.selected_key = None
        st.rerun()
        
    st.write("---")

    # ------------------------------------------------------
    # BƯỚC 1: XỬ LÝ LÝ THUYẾT TỔNG QUAN
    # ------------------------------------------------------
    if st.session_state.current_step == 1:
        st.header(f"📘 Bước 1: Tổng Quan & Biểu Hiện Của {current_key} Index")
        
        # Luồng gọi AI tự động
        if app_mode == "AI Tự Động (Real-time)" and not st.session_state.active_intro:
            st.toast("AI đang biên soạn nội dung, vui lòng đợi...")
            prompt = f"Viết một bài tổng quan ngắn gọn về chỉ số {current_key} đại diện cho năng lực {current_name}. Bao gồm: 1. Định nghĩa khoa học. 2. Tầm quan trọng. 3. Ba biểu hiện của người điểm cao và ba biểu hiện của người điểm thấp. Định dạng Markdown đẹp mắt."
            st.session_state.active_intro = generate_ai_content(prompt)
        
        # Giao diện hiển thị lý thuyết
        if app_mode == "AI Tự Động (Real-time)":
            if st.session_state.active_intro:
                st.markdown(st.session_state.active_intro)
            else:
                st.info("Hãy nhập API Key ở menu bên trái để AI tự tạo lý thuyết.")
        else:
            # Chế độ thủ công: Cho phép sửa trực tiếp văn bản
            edited_intro = st.text_area("✍️ Chỉnh sửa nội dung tổng quan (Hỗ trợ Markdown):", value=st.session_state.active_intro, height=250)
            if st.button("💾 Lưu chỉnh sửa tổng quan"):
                st.session_state.active_intro = edited_intro
                st.session_state.custom_db[current_key]["intro"] = edited_intro
                st.success("Đã lưu nội dung tổng quan thành công vào bộ nhớ!")
                st.rerun()
                
        st.write("---")
        if st.button("👉 Tiếp tục: Sang phần trắc nghiệm tính điểm", type="primary", use_container_width=True):
            st.session_state.current_step = 2
            st.rerun()

    # ------------------------------------------------------
    # BƯỚC 2: XỬ LÝ TRẮC NGHIỆM ĐỘNG
    # ------------------------------------------------------
    elif st.session_state.current_step == 2:
        st.header(f"📝 Bước 2: Bài Đánh Giá Trắc Nghiệm {current_key} Index")
        
        # Luồng gọi AI tạo câu hỏi tự động
        if app_mode == "AI Tự Động (Real-time)" and not st.session_state.active_questions:
            st.toast("AI đang thiết lập bộ đề tình huống...")
            prompt = f"""
            Tạo 3 câu hỏi trắc nghiệm tình huống thực tế khác nhau để đo lường chỉ số {current_key} ({current_name}). 
            Trả về dạng JSON chính xác là một danh sách các đối tượng, mỗi đối tượng gồm:
            {{"question": "Nội dung tình huống...", "options": {{"1": "Phương án 1đ", "2": "Phương án 2đ", "3": "Phương án 3đ", "4": "Phương án 4đ", "5": "Phương án 5đ"}}}}
            Lưu ý: Chỉ trả về chuỗi văn bản JSON hợp lệ, tuyệt đối không kèm ký tự markdown.
            """
            raw_json = generate_ai_content(prompt, json_mode=True)
            if raw_json:
                try: st.session_state.active_questions = json.loads(raw_json)
                except: st.error("Lỗi cấu trúc dữ liệu JSON từ AI. Vui lòng bấm thử lại.")

        # Hiển thị câu hỏi làm bài trắc nghiệm
        if st.session_state.active_questions:
            if app_mode == "Tự Thiết Lập (Tùy chỉnh & Lưu lại)":
                st.subheader("🛠️ Khu vực chỉnh sửa câu hỏi & đáp án cá nhân:")
                # Cho phép sửa đổi bộ câu hỏi bằng cấu trúc JSON văn bản đơn giản
                json_str = st.text_area("Chỉnh sửa cấu trúc câu hỏi dạng dữ liệu JSON:", value=json.dumps(st.session_state.active_questions, ensure_ascii=False, indent=2), height=200)
                if st.button("💾 Lưu chỉnh sửa câu hỏi"):
                    try:
                        parsed_json = json.loads(json_str)
                        st.session_state.active_questions = parsed_json
                        st.session_state.custom_db[current_key]["questions"] = parsed_json
                        st.success("Đã cập nhật bộ câu hỏi mới thành công!")
                        st.rerun()
