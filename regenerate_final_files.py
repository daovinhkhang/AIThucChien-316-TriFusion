import os
import re
import requests

# --- Cấu hình ---
API_KEY = "sk-LbG7ItIF-Lu8SPU0mtuINg"
API_URL = "https://api.thucchien.ai/v1/audio/speech"
OUTPUT_DIR = "podcast_audio_output"
MODEL = "gemini-2.5-pro-preview-tts"
SCRIPT_FILE_PATH = "/Users/daovinhkhang/thuc_chien_ai/Postcast.md"

# Thông tin từ script chính để đảm bảo nhất quán
VOICE_CHI_MAI = "Leda"
VOICE_NTV = "Zephyr"
SEED_CHI_MAI = 123
SEED_NTV = 456

# --- Các hàm chức năng ---

def get_all_dialogues(script_path):
    """Đọc kịch bản và trả về danh sách tất cả các đoạn thoại."""
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file kịch bản tại '{script_path}'")
        return []
    
    # Loại bỏ các ghi chú cảm xúc (ví dụ: (Thở dài...))
    content_no_emotions = re.sub(r'\(.*?\)', '', content)
    dialogues = re.findall(r"\*\*(NTV|Chị Mai):\*\*\s*(.*)", content_no_emotions)
    return dialogues

def create_audio_from_text(character, text, voice, seed, filename):
    """Gửi yêu cầu API để tạo audio."""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {"model": MODEL, "input": text.strip(), "voice": voice, "seed": seed}

    print(f"Đang tạo lại audio cho '{filename}': \"{text.strip()[:50]}...\"")
    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=90)
        if response.status_code == 200:
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"-> Đã lưu thành công file: {filepath}\n")
            return True
        else:
            print(f"!! Lỗi khi gọi API: {response.status_code} - {response.text}\n")
            return False
    except requests.exceptions.RequestException as e:
        print(f"!! Lỗi kết nối: {e}\n")
        return False

def main():
    print("--- Bắt đầu Script Bổ Sung Audio Còn Thiếu ---")
    
    all_dialogues = get_all_dialogues(SCRIPT_FILE_PATH)
    if not all_dialogues:
        return
        
    # Tạo một danh sách đầy đủ tất cả các file audio cần có
    full_file_list = []
    counters = {"Chị Mai": 0, "NTV": 0}
    for char, text in all_dialogues:
        counters[char] += 1
        index = counters[char]
        char_filename = "chị_mai" if char == "Chị Mai" else "ntv"
        filename = f"{char_filename}_{index:02d}.mp3"
        
        voice = VOICE_CHI_MAI if char == "Chị Mai" else VOICE_NTV
        seed = SEED_CHI_MAI if char == "Chị Mai" else SEED_NTV
        
        full_file_list.append({
            "character": char,
            "text": text,
            "voice": voice,
            "seed": seed,
            "filename": filename
        })

    # Xác định file nào bị thiếu và tạo lại chúng
    missing_files_to_create = [f for f in full_file_list if not os.path.exists(os.path.join(OUTPUT_DIR, f["filename"]))]
    
    if not missing_files_to_create:
        print("Không tìm thấy file nào bị thiếu. Tất cả đã đầy đủ.")
        return

    print(f"Phát hiện {len(missing_files_to_create)} file audio bị thiếu. Bắt đầu tạo lại...")
    
    success_count = 0
    for item in missing_files_to_create:
        if create_audio_from_text(item["character"], item["text"], item["voice"], item["seed"], item["filename"]):
            success_count += 1
            
    print("--- Hoàn tất ---")
    print(f"Đã tạo thành công {success_count}/{len(missing_files_to_create)} file audio.")

if __name__ == "__main__":
    main()
