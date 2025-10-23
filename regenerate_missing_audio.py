import os
import requests
import time

# --- Cấu hình ---
API_KEY = "sk-LbG7ItIF-Lu8SPU0mtuINg"
API_URL = "https://api.thucchien.ai/v1/audio/speech"
OUTPUT_DIR = "podcast_audio_output"
MODEL = "gemini-2.5-pro-preview-tts"

# Thông tin từ script chính để đảm bảo nhất quán
VOICE_CHI_MAI = "Leda"
VOICE_NTV = "Zephyr"
SEED_CHI_MAI = 123
SEED_NTV = 456

# Các đoạn thoại bị thiếu cần tái tạo
MISSING_DIALOGUES = [
    # (character, index, text, voice, seed, filename)
    ("NTV", 4, "Dạ…", VOICE_NTV, SEED_NTV, "ntv_04.mp3"),
    ("Chị Mai", 8, "Ừm…", VOICE_CHI_MAI, SEED_CHI_MAI, "chị_mai_08.mp3"),
]

# --- Hàm chức năng ---
def create_audio_from_text(character, text, voice, seed, filename):
    """
    Gửi yêu cầu đến API để chuyển văn bản thành âm thanh và lưu file kết quả.
    """
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "input": text,
        "voice": voice,
        "seed": seed
    }

    print(f"Đang tạo lại audio cho '{character}': \"{text}\"")

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        if response.status_code == 200:
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"-> Đã lưu thành công file: {filepath}\n")
            return True
        else:
            print(f"!! Lỗi khi gọi API cho '{character}':")
            print(f"  - Mã trạng thái: {response.status_code}")
            print(f"  - Phản hồi: {response.text}\n")
            return False
    except requests.exceptions.RequestException as e:
        print(f"!! Lỗi kết nối nghiêm trọng: {e}\n")
        return False

def main():
    print("--- Bắt đầu Script Tái Tạo Audio Bị Thiếu ---")
    success_count = 0
    for char, index, txt, vc, sd, fname in MISSING_DIALOGUES:
        if create_audio_from_text(char, txt, vc, sd, fname):
            success_count += 1
    print(f"--- Hoàn tất ---")
    print(f"Đã tạo thành công {success_count}/{len(MISSING_DIALOGUES)} file audio.")

if __name__ == "__main__":
    main()
