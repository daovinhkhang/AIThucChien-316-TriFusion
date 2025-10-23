import os
import re
import subprocess

# --- Cấu hình ---
SCRIPT_FILE_PATH = "/Users/daovinhkhang/thuc_chien_ai/Postcast.md"
AUDIO_DIR = "podcast_audio_output"
OUTPUT_FILE = "podcast_final_no_pauses.mp3"
FFMPEG_INPUT_LIST = "inputs_no_pauses.txt"

# --- Hàm chức năng ---
def get_dialogue_order(script_path):
    """
    Đọc file kịch bản và trả về một danh sách các tên file audio theo đúng thứ tự.
    """
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file kịch bản tại '{script_path}'")
        return []

    dialogues = re.findall(r"\*\*(NTV|Chị Mai):\*\*\s*(.*)", content)
    
    ordered_files = []
    counters = {"Chị Mai": 0, "NTV": 0}
    
    for character, _ in dialogues:
        counters[character] += 1
        index = counters[character]
        
        char_filename = "chị_mai" if character == "Chị Mai" else "ntv"
        filename = f"{char_filename}_{index:02d}.mp3"
        ordered_files.append(filename)
        
    return ordered_files

def merge_audios(file_list, audio_dir, output_file):
    """
    Sử dụng ffmpeg để ghép các file audio theo danh sách đã cho (không có khoảng lặng).
    """
    input_list_path = os.path.join(audio_dir, FFMPEG_INPUT_LIST)
    
    existing_files_count = 0
    with open(input_list_path, 'w', encoding='utf-8') as f:
        for filename in file_list:
            filepath = os.path.join(audio_dir, filename)
            if os.path.exists(filepath):
                f.write(f"file '{filename}'\n")
                existing_files_count += 1
    
    if existing_files_count == 0:
        print("Không tìm thấy file audio nào để ghép.")
        return

    print(f"Đã xác định được {existing_files_count} file audio tồn tại để ghép.")

    command = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", FFMPEG_INPUT_LIST,
        "-q:a", "0",
        output_file
    ]
    
    print(f"\nĐang thực thi lệnh ffmpeg để ghép {existing_files_count} file...")
    try:
        subprocess.run(command, check=True, capture_output=True, text=True, cwd=audio_dir)
        print(f"\n--- THÀNH CÔNG! ---")
        print(f"Đã ghép các file audio thành công (không có khoảng lặng).")
        print(f"File hoàn chỉnh đã được lưu tại: {os.path.join(audio_dir, output_file)}")
    except Exception as e:
        print(f"\n!! LỖI trong quá trình ghép file: {e}")
    finally:
        try:
            os.remove(input_list_path)
        except OSError:
            pass

def main():
    print("--- Bắt đầu Script Ghép Audio (Không Khoảng Lặng) ---")
    ordered_list = get_dialogue_order(SCRIPT_FILE_PATH)
    if not ordered_list:
        return
    merge_audios(ordered_list, AUDIO_DIR, OUTPUT_FILE)

if __name__ == "__main__":
    main()
