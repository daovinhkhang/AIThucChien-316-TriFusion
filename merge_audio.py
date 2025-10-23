import os
import re
import subprocess
import random

# --- Cấu hình ---
SCRIPT_FILE_PATH = "/Users/daovinhkhang/thuc_chien_ai/Postcast.md"
AUDIO_DIR = "podcast_audio_output"
OUTPUT_FILE = "podcast_final_natural_pauses.mp3" # Đổi tên file output mới
FFMPEG_INPUT_LIST = "inputs_with_pauses.txt"

# Cấu hình khoảng lặng (tính bằng giây)
MIN_PAUSE = 0.5
MAX_PAUSE = 1.5

# --- Hàm chức năng ---
def create_silent_clip(duration, output_path):
    """
    Sử dụng ffmpeg để tạo một file audio im lặng với thời lượng cho trước.
    """
    command = [
        "ffmpeg",
        "-y",
        "-f", "lavfi",
        "-i", f"anullsrc=r=24000:cl=mono", # Tạo nguồn âm thanh im lặng
        "-t", str(duration), # Thời lượng
        "-q:a", "0",
        output_path
    ]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n!! LỖI khi tạo file im lặng: {e.stderr}")
        return False
    except FileNotFoundError:
        print("\n!! LỖI: Lệnh 'ffmpeg' không được tìm thấy.")
        return False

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
        
        # Chuyển đổi tên nhân vật cho phù hợp với tên file
        char_filename = character.lower().replace(' ', '_')
        if character == "Chị Mai":
            char_filename = "chị_mai"

        filename = f"{char_filename}_{index:02d}.mp3"
        ordered_files.append(filename)
        
    return ordered_files

def merge_audios_with_pauses(file_list, audio_dir, output_file):
    """
    Tạo các khoảng lặng ngẫu nhiên và sử dụng ffmpeg để ghép các file audio.
    """
    temp_silent_files = []
    final_file_list = []
    
    print("Chuẩn bị file và tạo các khoảng lặng ngẫu nhiên...")

    # Lấy danh sách các file audio thực sự tồn tại
    existing_dialogue_files = [f for f in file_list if os.path.exists(os.path.join(audio_dir, f))]

    for i, filename in enumerate(existing_dialogue_files):
        # Thêm file lời thoại vào danh sách cuối cùng
        final_file_list.append(filename)

        # Nếu không phải file cuối cùng, thêm một khoảng lặng
        if i < len(existing_dialogue_files) - 1:
            pause_duration = random.uniform(MIN_PAUSE, MAX_PAUSE)
            silent_filename = f"temp_silent_{i}.mp3"
            silent_filepath = os.path.join(audio_dir, silent_filename)
            
            if create_silent_clip(pause_duration, silent_filepath):
                temp_silent_files.append(silent_filepath)
                final_file_list.append(silent_filename)
            else:
                print("!! Bỏ qua việc thêm khoảng lặng do lỗi tạo file.")

    # Tạo file inputs.txt từ danh sách cuối cùng
    input_list_path = os.path.join(audio_dir, FFMPEG_INPUT_LIST)
    with open(input_list_path, 'w', encoding='utf-8') as f:
        for filename in final_file_list:
            f.write(f"file '{filename}'\n")

    print(f"Đã xác định được {len(existing_dialogue_files)} file thoại và tạo {len(temp_silent_files)} khoảng lặng.")

    # Xây dựng và thực thi lệnh ffmpeg
    command = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", FFMPEG_INPUT_LIST,
        "-q:a", "0",
        output_file
    ]
    
    print(f"\nĐang thực thi lệnh ffmpeg để ghép {len(final_file_list)} file...")
    try:
        subprocess.run(command, check=True, capture_output=True, text=True, cwd=audio_dir)
        print(f"\n--- THÀNH CÔNG! ---")
        print(f"Đã ghép các file audio thành công với các khoảng lặng tự nhiên.")
        print(f"File hoàn chỉnh đã được lưu tại: {os.path.join(audio_dir, output_file)}")
    except Exception as e:
        print(f"\n!! LỖI trong quá trình ghép file: {e}")
    finally:
        # Dọn dẹp các file im lặng tạm thời
        print("\nĐang dọn dẹp các file tạm thời...")
        for temp_file in temp_silent_files:
            try:
                os.remove(temp_file)
            except OSError as e:
                print(f"Lỗi khi xóa file {temp_file}: {e}")
        # Dọn dẹp file list
        try:
            os.remove(input_list_path)
            print("Đã dọn dẹp xong.")
        except OSError as e:
            print(f"Lỗi khi xóa file {input_list_path}: {e}")

def main():
    print("--- Bắt đầu Script Ghép Audio Podcast Với Khoảng Lặng Tự Nhiên ---")
    
    # Lấy thứ tự file từ kịch bản
    ordered_list = get_dialogue_order(SCRIPT_FILE_PATH)
    if not ordered_list:
        return
        
    # Thực hiện ghép file
    merge_audios_with_pauses(ordered_list, AUDIO_DIR, OUTPUT_FILE)

if __name__ == "__main__":
    main()
