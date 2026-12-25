# Hướng dẫn chạy và đóng gói VI → EN Prompt Studio

Tài liệu này hướng dẫn cách chạy trực tiếp ứng dụng cửa sổ độc lập **`vi_en_prompt_studio.py`** trên máy tính và cách đóng gói thành file chạy độc lập (`.exe` trên Windows / `.app` trên macOS / binary trên Linux).

## 1. Yêu cầu trước khi bắt đầu

* **Python 3.9 trở lên** (ứng dụng chỉ dùng thư viện chuẩn có sẵn của Python, **không cần cài thêm package** khi chạy từ mã nguồn).

* **Kết nối Internet** để gọi Gemini API.

* **Gemini API Key** (lấy tại [Google AI Studio](https://aistudio.google.com/apikey)).

Kiểm tra Python đã được cài đặt chưa bằng cách mở Terminal / Command Prompt và gõ:

```
python --version

```

*(Trên macOS hoặc Linux, nếu lệnh `python` không hoạt động, hãy dùng `python3 --version`.)*

## 2. Cách chạy trực tiếp trên máy tính

Đặt file `vi_en_prompt_studio.py` vào một thư mục cố định (ví dụ `D:\Tools\VI-EN-Prompt-Studio\`), sau đó mở Terminal / Command Prompt tại thư mục đó và chạy:

### Windows

```
python vi_en_prompt_studio.py

```

**Mẹo ẩn cửa sổ đen (CMD) trên Windows:**

Đổi tên file từ `vi_en_prompt_studio.py` thành `vi_en_prompt_studio.pyw`. Sau đó bạn có thể nhấp đúp chuột để mở thẳng cửa sổ ứng dụng.

### macOS

```
python3 vi_en_prompt_studio.py

```

### Linux

Nếu máy chưa có sẵn `tkinter`, cài thêm gói hệ thống trước:

```
# Ubuntu / Debian
sudo apt update && sudo apt install -y python3-tk

# Sau đó chạy ứng dụng
python3 vi_en_prompt_studio.py

```

## 3. Cấu hình Gemini API lần đầu

1. Khi mở ứng dụng lần đầu, khung **Cấu hình Gemini API** sẽ tự động hiển thị.

2. Dán **Gemini API Key** vào ô nhập (có thể bấm nút **Hiện/Ẩn** để kiểm tra).

3. Chọn **Model Gemini** (mặc định: `gemini-3.5-flash-lite` — nhanh và tiết kiệm). Nếu muốn dùng model mới khác, chọn **Tự nhập mã model...**.

4. Bấm **Lưu cấu hình**.

Toàn bộ cấu hình (API Key, model, chế độ mặc định) và tối đa **15 lịch sử chuyển đổi gần nhất** được lưu cục bộ trên máy tại:

* **Windows:** `C:\Users\<TenUser>\.vi_en_prompt_studio\config.json`

* **macOS / Linux:** `~/.vi_en_prompt_studio/config.json`

### Phím tắt và thao tác nhanh

* **`Ctrl + Enter`** (Windows/Linux) hoặc **`Cmd + Enter`** (macOS): Chuyển prompt tiếng Việt sang tiếng Anh.

* **Copy Prompt Tiếng Anh**: Sao chép ngay vào clipboard hệ điều hành.

* **Nút các AI phổ biến**:

  * **ChatGPT, Claude, Perplexity, Grok, Copilot**: Tự động điền sẵn prompt qua URL *và* copy dự phòng vào clipboard.

  * **Gemini, DeepSeek, AI Studio**: Mở trang AI và copy sẵn prompt để bạn chỉ cần nhấn `Ctrl + V` (hoặc `Cmd + V`).

## 4. Đóng gói thành file chạy độc lập (không cần cài Python)

Đóng gói giúp bạn mang ứng dụng sang máy tính khác chạy ngay mà không cần cài Python.

### Bước 1: Cài đặt PyInstaller

```
pip install pyinstaller

```

*(Trên macOS/Linux có thể cần dùng `pip3 install pyinstaller`.)*

### Bước 2: Chạy lệnh đóng gói theo hệ điều hành

#### Windows (tạo file `.exe`)

Mở Command Prompt tại thư mục chứa `vi_en_prompt_studio.py` và chạy:

```
pyinstaller --onefile --noconsole --name "VI-EN-Prompt-Studio" vi_en_prompt_studio.py

```

Nếu có file icon riêng (ví dụ `app.ico` đặt cùng thư mục), thêm tham số `--icon=app.ico`:

```
pyinstaller --onefile --noconsole --icon=app.ico --name "VI-EN-Prompt-Studio" vi_en_prompt_studio.py

```

* File thành phẩm nằm tại: **`dist\VI-EN-Prompt-Studio.exe`**

* Bạn có thể copy file `.exe` này ra Desktop hoặc bất kỳ thư mục nào và ghim vào Taskbar để dùng.

#### macOS (tạo file `.app`)

```
pyinstaller --onefile --windowed --name "VI-EN-Prompt-Studio" vi_en_prompt_studio.py

```

* File thành phẩm nằm tại: **`dist/VI-EN-Prompt-Studio.app`** (kéo vào thư mục `Applications` để sử dụng như app bình thường).

#### Linux (tạo file thực thi)

```
pyinstaller --onefile --noconsole --name "VI-EN-Prompt-Studio" vi_en_prompt_studio.py

```

* File thành phẩm nằm tại: **`dist/VI-EN-Prompt-Studio`**

* Cấp quyền chạy nếu cần: `chmod +x dist/VI-EN-Prompt-Studio`

### Bước 3: Dọn file tạm sau khi đóng gói (tùy chọn)

Sau khi đã lấy file trong thư mục `dist/`, bạn có thể xóa các file/thư mục tạm sinh ra trong lúc đóng gói:

* Thư mục `build/`

* File `VI-EN-Prompt-Studio.spec`

## 5. Khắc phục các lỗi thường gặp

| Vấn đề | Nguyên nhân & Cách xử lý | 
| ----- | ----- | 
| `'python' is not recognized...` (Windows) | Python chưa được thêm vào biến môi trường `PATH`. Cài lại Python từ python.org và **tích chọn "Add Python to PATH"**, hoặc chạy bằng `py vi_en_prompt_studio.py`. | 
| `No module named 'tkinter'` (Linux) | Cài bổ sung gói `python3-tk` (Ubuntu/Debian: `sudo apt install python3-tk`). | 
| `Lỗi Gemini API: API key not valid` | Kiểm tra lại API Key không bị thừa dấu cách ở đầu/cuối và key vẫn còn hiệu lực trên Google AI Studio. | 
| `Lỗi Gemini API: models/... is not found` | Tên model không còn hỗ trợ trên tài khoản/phiên bản API hiện tại. Mở mục **Cấu hình API Key** và đổi sang model khác (ví dụ `gemini-3.5-flash-lite` hoặc `gemini-2.5-flash-lite`). | 
| Windows Defender / SmartScreen cảnh báo file `.exe` | File `.exe` đóng gói bằng PyInstaller chưa được ký số (code signing). Chọn **More info → Run anyway** nếu bạn tự đóng gói từ file gốc của mình. | 
| Nút gửi qua AI không tự điền nội dung | Một số trình duyệt hoặc nền tảng giới hạn độ dài URL. Nội dung tiếng Anh **đã được tự động copy sẵn**, bạn chỉ cần nhấn `Ctrl + V` (`Cmd + V`) trong ô chat của AI đó. | 
| Muốn xóa sạch cấu hình / API Key đã lưu | Đóng ứng dụng và xóa file `~/.vi_en_prompt_studio/config.json`. | 

## 6. Lưu ý bảo mật

* **Không chia sẻ** file `~/.vi_en_prompt_studio/config.json` vì file này chứa Gemini API Key cá nhân của bạn.

* File `.exe` / `.app` được đóng gói từ `vi_en_prompt_studio.py` **không chứa sẵn API Key**, nên bạn có thể chia sẻ file cài đặt đó cho người khác an toàn (mỗi máy sẽ tự nhập API Key riêng khi mở).