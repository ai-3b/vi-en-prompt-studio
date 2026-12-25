# VI → EN Prompt Studio

Ứng dụng cửa sổ chạy độc lập trên máy tính (không phụ thuộc trình duyệt) giúp nhập **prompt tiếng Việt**, tự động chuyển sang **tiếng Anh** bằng **Gemini API**, có nút **Copy Prompt Tiếng Anh** và **chuyển nhanh sang các AI phổ biến**.

## Tính năng chính

- **Cửa sổ native độc lập** viết bằng Python chuẩn (`tkinter`), không cần cài thêm package bên ngoài.
- **Tích hợp Gemini API** chạy trên luồng nền (không làm đơ giao diện), hỗ trợ nhiều model (`gemini-3.5-flash-lite`, `gemini-helium`, `gemini-4-hydrogen`, `gemini-4-neon`, `gemini-2.5-flash-lite`, hoặc tự nhập mã model).
- **4 chế độ chuyển đổi prompt:** Dịch sát nghĩa, Tối ưu Prompt AI, Prompt Ảnh / Video, Code / Kỹ thuật.
- **Copy 1 chạm & Gửi qua AI phổ biến:** ChatGPT, Claude, Gemini, Perplexity, Grok, Copilot, DeepSeek, AI Studio (tự động copy dự phòng vào clipboard).
- **Lưu cấu hình & lịch sử cục bộ** tại `~/.vi_en_prompt_studio/config.json` (tối đa 15 prompt gần nhất).
- **Kèm bản Web HTML** dự phòng tại `web/viet-to-eng-prompt-tool.html`.

## Cấu trúc dự án

```text
vi-en-prompt-studio/
├── .github/workflows/build-release.yml   # Tự động build Windows/macOS/Linux khi push tag v*
├── docs/HUONG_DAN_CHAY_VA_DONG_GOI.md    # Hướng dẫn chi tiết chạy & đóng gói
├── scripts/
│   ├── build_windows.bat                 # Script đóng gói .exe trên Windows
│   └── build_unix.sh                     # Script đóng gói trên macOS / Linux
├── src/vi_en_prompt_studio.py            # Mã nguồn ứng dụng desktop chính
├── web/viet-to-eng-prompt-tool.html      # Phiên bản web 1 file (tùy chọn)
├── .gitignore
├── LICENSE
├── pyproject.toml
└── requirements.txt
```

## Chạy nhanh

```bash
# Windows
python src/vi_en_prompt_studio.py

# macOS / Linux
python3 src/vi_en_prompt_studio.py
```

*(Trên Ubuntu/Debian nếu thiếu tkinter: `sudo apt install python3-tk`)*

## Đóng gói file chạy độc lập

- **Windows:** Chạy `scripts\build_windows.bat` → nhận file `dist\VI-EN-Prompt-Studio.exe`.
- **macOS / Linux:** Chạy `./scripts/build_unix.sh` → nhận file trong `dist/`.
- **Tự động trên GitHub Actions:** Tạo tag phiên bản và push lên GitHub:
  ```bash
  git tag v1.0.0
  git push origin v1.0.0
  ```
  GitHub Actions sẽ tự build và đính kèm bản Windows `.exe`, macOS `.app.zip`, và Linux binary vào mục **Releases**.

Xem thêm tại [docs/HUONG_DAN_CHAY_VA_DONG_GOI.md](docs/HUONG_DAN_CHAY_VA_DONG_GOI.md).

## Đưa dự án lên GitHub

```bash
git init
git add .
git commit -m "Initial commit: VI-EN Prompt Studio"
git branch -M main
git remote add origin https://github.com/<TEN-USER-CUA-BAN>/vi-en-prompt-studio.git
git push -u origin main
```

## Bảo mật

- File `~/.vi_en_prompt_studio/config.json` chứa Gemini API Key cá nhân **không** nằm trong repository và đã được chặn trong `.gitignore`.
- Không commit hoặc chia sẻ API Key lên GitHub.

## Giấy phép

Phát hành theo giấy phép [MIT](LICENSE).
