import os
import requests
import sys

# --- Cấu hình ---
API_KEY = "sk-LbG7ItIF-Lu8SPU0mtuINg"
API_URL = "https://api.thucchien.ai/v1/audio/speech"
OUTPUT_DIR = "voice_test_output"
MODEL = "gemini-2.5-pro-preview-tts"
DEFAULT_TEXT = "Thật sự là… dạo này tôi cảm thấy mình bị lạc lõng quá. Mọi thứ thay đổi nhanh đến chóng mặt."

# --- Hàm chức năng ---

def test_voice(voice_name):
    """
    Gửi yêu cầu API để tạo audio cho một giọng nói cụ thể.
    """
    if not voice_name:
        print("Lỗi: Tên giọng nói không được để trống.")
        return

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "input": DEFAULT_TEXT,
        "voice": voice_name
    }

    print(f"Đang kiểm tra giọng nói: '{voice_name}'...")

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)

        if response.status_code == 200:
            filename = f"test_{voice_name}.mp3"
            filepath = os.path.join(OUTPUT_DIR, filename)

            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"-> Thành công! Đã lưu file: {filepath}\n")
        else:
            print(f"!! Lỗi khi kiểm tra giọng '{voice_name}':")
            print(f"  - Mã trạng thái: {response.status_code}")
            print(f"  - Phản hồi: {response.text}\n")

    except requests.exceptions.RequestException as e:
        print(f"!! Lỗi kết nối nghiêm trọng: {e}\n")

def main():
    """
    Hàm chính để chạy script.
    """
    print("--- Script Kiểm Tra Giọng Nói Tự Động ---")
    print("Cung cấp tên các giọng nói cần kiểm tra, cách nhau bởi dấu phẩy.")
    print("Ví dụ: Zephyr,Puck,Charon,Erinome")

    # Tạo thư mục output nếu chưa có
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Đã tạo thư mục output: '{OUTPUT_DIR}'")

    # Lấy danh sách giọng nói từ người dùng hoặc từ tham số dòng lệnh
    if len(sys.argv) > 1:
        voice_list_str = sys.argv[1]
        print(f"\nSử dụng danh sách giọng nói từ tham số: {voice_list_str}")
    else:
        voice_list_str = input("Nhập danh sách giọng nói: ")

    voices_to_test = [v.strip() for v in voice_list_str.split(',') if v.strip()]

    if not voices_to_test:
        print("Không có giọng nói nào được nhập. Kết thúc.")
        return

    print(f"\nSẽ kiểm tra {len(voices_to_test)} giọng nói...")
    for voice in voices_to_test:
        test_voice(voice)

    print("--- Hoàn tất kiểm tra ---")
    print(f"Các file audio mẫu đã được lưu trong thư mục: '{OUTPUT_DIR}'")

if __name__ == "__main__":
    main()
