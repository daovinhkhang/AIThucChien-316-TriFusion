import os
import subprocess
import sys

def change_speed(input_file, output_file, speed=0.9):
    """
    Sử dụng ffmpeg để thay đổi tốc độ của một file audio.
    """
    if not os.path.exists(input_file):
        print(f"Lỗi: File input '{input_file}' không tồn tại.")
        return

    # Xây dựng lệnh ffmpeg với bộ lọc "atempo"
    # atempo chỉ chấp nhận giá trị từ 0.5 đến 100.0
    command = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        "-filter:a", f"atempo={speed}",
        output_file
    ]

    print(f"Đang thay đổi tốc độ file '{input_file}' xuống {speed}x...")
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
        print("\n--- THÀNH CÔNG! ---")
        print(f"File mới đã được lưu tại: {output_file}")
    except FileNotFoundError:
        print("\n!! LỖI: Lệnh 'ffmpeg' không được tìm thấy.")
        print("Vui lòng đảm bảo bạn đã cài đặt ffmpeg và nó nằm trong PATH hệ thống.")
    except subprocess.CalledProcessError as e:
        print("\n!! LỖI: Quá trình xử lý bằng ffmpeg đã thất bại.")
        print(f"Lỗi chi tiết:\n{e.stderr}")

def main():
    """
    Hàm chính để chạy script.
    """
    print("--- Script Thay Đổi Tốc Độ Audio ---")
    
    # Lấy các tham số từ dòng lệnh
    if len(sys.argv) != 4:
        print("Cách sử dụng: python3 change_audio_speed.py <input_file> <output_file> <speed>")
        print("Ví dụ: python3 change_audio_speed.py podcast.mp3 podcast_slow.mp3 0.9")
        return
        
    input_f = sys.argv[1]
    output_f = sys.argv[2]
    try:
        speed_val = float(sys.argv[3])
        if not (0.5 <= speed_val <= 100.0):
            raise ValueError("Tốc độ phải nằm trong khoảng từ 0.5 đến 100.0")
    except ValueError as e:
        print(f"Lỗi: Tốc độ không hợp lệ. {e}")
        return

    change_speed(input_f, output_f, speed_val)

if __name__ == "__main__":
    main()
