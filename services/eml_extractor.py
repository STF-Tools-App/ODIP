# ══════════════════════════════════════════════
#  LOGIC: Extract
# ══════════════════════════════════════════════
import csv
import email
import os
from email import policy

from bs4 import BeautifulSoup

from config.settings import CSV_FILE


def run_extract(eml_path: str, output_file: str, log_fn, done_fn):
    """Chạy trong thread riêng – trích xuất biên lai từ file EML."""
    try:
        log_fn("📂 Đang đọc file EML…")
        with open(eml_path, "rb") as f:
            msg = email.message_from_binary_file(f, policy=policy.default)

        html_body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/html":
                    html_body = part.get_payload(decode=True).decode(
                        part.get_content_charset() or "utf-8", errors="ignore"
                    )
                    break
        else:
            if msg.get_content_type() == "text/html":
                html_body = msg.get_payload(decode=True).decode(
                    msg.get_content_charset() or "utf-8", errors="ignore"
                )

        if not html_body:
            done_fn(False, "Không tìm thấy nội dung HTML trong email.")
            return

        log_fn("🔍 Đang phân tích bảng dữ liệu HTML…")
        soup = BeautifulSoup(html_body, "html.parser")
        tables = soup.find_all("table")
        if len(tables) < 4:
            done_fn(False, f"Email chỉ có {len(tables)} bảng, cần ít nhất 4.")
            return

        main_table = tables[3]
        rows = main_table.find_all("tr")
        header_cells = rows[1].find_all(["td", "th"])
        headers = [c.get_text(strip=True) for c in header_cells]

        extracted = []
        for row in rows[2:]:
            cells = row.find_all(["td", "th"])
            if len(cells) < len(headers):
                continue
            row_data = {}
            for i, cell in enumerate(cells):
                col = headers[i]
                if col == "Link tra cứu":
                    a = cell.find("a")
                    row_data[col] = a.get("href") if a else cell.get_text(strip=True)
                else:
                    row_data[col] = cell.get_text(strip=True)
            extracted.append(row_data)

        # Tạo thư mục nếu chưa tồn tại
        output_dir = os.path.dirname(output_file)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_file, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(extracted)

        log_fn(f"✅ Trích xuất thành công {len(extracted)} biên lai.")
        log_fn(f"💾 Đã lưu tại: {os.path.abspath(output_file)}")

        done_fn(
            True,
            f"Hoàn thành! {len(extracted)} biên lai → {os.path.basename(output_file)}"
        )
    except Exception as e:
        done_fn(False, str(e))
