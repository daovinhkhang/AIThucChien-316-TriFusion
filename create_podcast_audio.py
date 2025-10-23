import os
import re
import requests
import time

# --- Cấu hình ---
API_KEY = "sk-LbG7ItIF-Lu8SPU0mtuINg"
# Dựa vào tài liệu và các API tương tự, đây là endpoint giả định.
# Bạn có thể cần điều chỉnh nếu endpoint chính xác khác.
API_URL = "https://api.thucchien.ai/v1/audio/speech"
SCRIPT_FILE_PATH = "/Users/daovinhkhang/thuc_chien_ai/Postcast.md"
OUTPUT_DIR = "podcast_audio_output"

# Chọn giọng nói cho các nhân vật.
# Các tên giọng nói được lấy từ tài liệu API chính thức.
# https://docs.thucchien.ai/docs/api-reference/text-to-speech
# Tôi chọn 2 tông giọng khác nhau để tạo sự tương phản.
VOICE_CHI_MAI = "Leda"  # Giọng nữ ấm, trầm, thể hiện sự từng trải và ưu tư.
VOICE_NTV = "Zephyr" # Giọng nữ chuyên nghiệp, trong trẻo, truyền cảm.

# Sử dụng seed cố định cho mỗi nhân vật để đảm bảo giọng nói nhất quán (nếu API hỗ trợ)
SEED_CHI_MAI = 123
SEED_NTV = 456

# --- Các hàm chức năng ---

def parse_script(file_path):
    """
    Đọc file kịch bản Markdown và trích xuất các đoạn hội thoại của các nhân vật.
    Hàm này cũng sẽ loại bỏ các ghi chú về cảm xúc trong ngoặc đơn.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file kịch bản tại '{file_path}'")
        return []

    # Sử dụng regex để tìm các dòng thoại của nhân vật (ví dụ: **Chị Mai:** ...)
    dialogues = re.findall(r"\*\*(NTV|Chị Mai):\*\*\s*(.*)", content)

    # Dọn dẹp các ghi chú trong ngoặc đơn như (Thở dài nhẹ) khỏi lời thoại
    cleaned_dialogues = []
    for character, text in dialogues:
        cleaned_text = re.sub(r'\(.*?\)', '', text).strip()
        if cleaned_text:
            cleaned_dialogues.append((character, cleaned_text))

    return cleaned_dialogues

def create_audio_from_text(character, text, index):
    """
    Gửi yêu cầu đến API để chuyển văn bản thành âm thanh và lưu file kết quả.
    """
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # Chọn giọng nói và seed tương ứng với nhân vật
    voice = VOICE_CHI_MAI if character == "Chị Mai" else VOICE_NTV
    seed = SEED_CHI_MAI if character == "Chị Mai" else SEED_NTV

    payload = {
        "model": "gemini-2.5-pro-preview-tts",  # Cập nhật model chính xác
        "input": text,
        "voice": voice,
        "seed": seed # Thêm seed để đảm bảo sự nhất quán
    }

    print(f"Đang tạo audio cho '{character}' (đoạn {index}) với seed {seed}: \"{text[:40]}...\"")

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=90)

        if response.status_code == 200:
            # Tạo tên file theo format: ten_nhan_vat_so_thu_tu.mp3
            filename = f"{character.lower().replace(' ', '_')}_{index:02d}.mp3"
            filepath = os.path.join(OUTPUT_DIR, filename)

            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"-> Đã lưu thành công file: {filepath}")
            return True
        else:
            print(f"!! Lỗi khi gọi API cho '{character}' (đoạn {index}):")
            print(f"  - Mã trạng thái: {response.status_code}")
            print(f"  - Phản hồi: {response.text}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"!! Lỗi nghiêm trọng khi kết nối tới API: {e}")
        return False

def main():
    """
    Hàm chính điều phối toàn bộ quá trình: tạo thư mục, đọc kịch bản, và tạo file audio.
    """
    print("--- Bắt đầu Script Tạo Audio cho Podcast ---")

    # 1. Tạo thư mục output nếu chưa tồn tại
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Đã tạo thư mục output: '{OUTPUT_DIR}'")

    # 2. Đọc và phân tích kịch bản từ file Markdown
    dialogues = parse_script(SCRIPT_FILE_PATH)
    if not dialogues:
        print("Không tìm thấy đoạn hội thoại nào trong kịch bản. Kết thúc script.")
        return

    print(f"Đã tìm thấy tổng cộng {len(dialogues)} đoạn hội thoại.")

    # 3. Tạo audio cho từng đoạn hội thoại
    counters = {"Chị Mai": 0, "NTV": 0}
    success_count = 0

    for character, text in dialogues:
        counters[character] += 1
        index = counters[character]
        if create_audio_from_text(character, text, index):
            success_count += 1
        
        # Thêm một khoảng nghỉ nhỏ giữa các lần gọi API để tránh bị giới hạn tốc độ
        time.sleep(1)

    print("\n--- Script đã thực thi xong ---")
    print(f"Tổng cộng đã tạo thành công {success_count}/{len(dialogues)} file audio.")
    print(f"Tất cả các file được lưu trong thư mục: '{OUTPUT_DIR}'")

if __name__ == "__main__":
    main()
