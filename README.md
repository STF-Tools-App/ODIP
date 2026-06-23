# 🧾 ODIP - Outlook Data Ingestion Pipeline

Ứng dụng desktop hỗ trợ:

* Trích xuất danh sách biên lai từ email EML.
* Tự động tạo file CSV chứa thông tin biên lai.
* Tự động đăng nhập trang tra cứu hóa đơn.
* Nhận diện Captcha bằng OCR.
* Tải hàng loạt file PDF biên lai.
* Giao diện đồ họa được xây dựng bằng CustomTkinter.

---

# 🚀 Tính năng

## 1. Trích xuất dữ liệu từ Email

* Đọc file `.eml`
* Phân tích nội dung HTML
* Trích xuất bảng danh sách biên lai
* Lưu thành file CSV

Ví dụ:

| STT | Mã biên lai | Mã tra cứu |
| --- | ----------- | ---------- |
| 1   | BL001       | TC001      |
| 2   | BL002       | TC002      |

---

## 2. Tự động tải PDF

Chương trình:

1. Đọc danh sách từ CSV
2. Truy cập cổng tra cứu VNPT
3. Điền:

   * Mã biên lai
   * Mã tra cứu
4. Nhận diện Captcha bằng OCR
5. Tải PDF
6. Lưu vào thư mục cục bộ

---

## 3. Giao diện Desktop

### Tab Trích xuất

* Chọn file EML
* Xem log xử lý
* Tạo file CSV

### Tab Tải PDF

* Hiển thị số lượng biên lai
* Theo dõi tiến độ
* Tự động tải PDF
* Xem log realtime

---

# 📂 Cấu trúc thư mục

```text
_receipt_manager/
│
├── main.py
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── services/
│   ├── __init__.py
│   ├── eml_extractor.py
│   ├── captcha_solver.py
│   ├── _client.py
│   ├── pdf_downloader.py
│   └── csv_repository.py
│
├── utils/
│   ├── __init__.py
│   ├── logger.py
│   └── file_utils.py
│
├── ui/
│   ├── __init__.py
│   │
│   ├── app.py
│   │
│   ├── widgets/
│   │   ├── __init__.py
│   │   └── log_console.py
│   │
│   └── tabs/
│       ├── __init__.py
│       ├── extract_tab.py
│       └── download_tab.py
│
├── data/
│   ├── danh_sach_bien_lai.csv
│   └── bien_lai_pdf/
│
├── requirements.txt
└── README.md
```

---

# ⚙️ Công nghệ sử dụng

| Thành phần       | Công nghệ      |
| ---------------- | -------------- |
| GUI              | CustomTkinter  |
| HTML Parsing     | BeautifulSoup4 |
| Automation       | Playwright     |
| OCR Captcha      | ddddocr        |
| Async Processing | asyncio        |
| Email Parsing    | email package  |
| Data Storage     | CSV            |

---

# 🔧 Cài đặt

## Clone project

```bash
git clone https://github.com/yourusername/-receipt-manager.git

cd -receipt-manager
```

## Tạo môi trường ảo

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

## Cài đặt thư viện

```bash
pip install -r requirements.txt
```

## Cài đặt Playwright

```bash
playwright install
```

---

# ▶️ Chạy chương trình

```bash
python main.py
```

---

# 📊 Luồng xử lý

```text
EML File
    │
    ▼
EML Extractor
    │
    ▼
CSV Repository
    │
    ▼
 Client
    │
    ▼
Captcha Solver
    │
    ▼
PDF Downloader
    │
    ▼
PDF Storage
```

---

# 📈 Hướng phát triển

* Hỗ trợ Outlook API
* Hỗ trợ file MSG
* Hỗ trợ đa luồng tải PDF
* Tự động đọc email từ Outlook Desktop
* Xuất Excel thay vì CSV
* Dashboard thống kê
* Logging ra file
* SQLite Database
* Docker Deployment

---

# 📝 License

MIT License

Copyright (c) 2026

---

# 👨‍💻 Author

Developed for invoice processing automation and bulk PDF retrieval from  invoice portal.

Tech Stack:
Python • Playwright • OCR • CustomTkinter • Automation
