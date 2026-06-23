# ══════════════════════════════════════════════
#  LOGIC: Download  (async, chạy trong thread)
# ══════════════════════════════════════════════
import asyncio
import csv
import os

from config.settings import CSV_FILE, PDF_FOLDER


def run_download(log_fn, progress_fn, done_fn):
    asyncio.run(_download_main(log_fn, progress_fn, done_fn))

async def _download_main(log_fn, progress_fn, done_fn):
    try:
        import ddddocr
        from playwright.async_api import async_playwright, Error
    except ImportError as e:
        done_fn(False, f"Thiếu thư viện: {e}")
        return

    if not os.path.exists(CSV_FILE):
        done_fn(False, f"Không tìm thấy '{CSV_FILE}'. Hãy chạy bước Trích xuất trước.")
        return

    os.makedirs(PDF_FOLDER, exist_ok=True)

    log_fn("🤖 Đang tải mô hình giải mã Captcha…")
    ocr = ddddocr.DdddOcr(show_ad=False)

    receipts = []
    with open(CSV_FILE, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            receipts.append(row)

    total = len(receipts)
    log_fn(f"📋 Tổng số biên lai cần tải: {total}")

    async with async_playwright() as p:
        log_fn("🌐 Đang khởi động trình duyệt Chrome…")
        try:
            browser = await p.chromium.launch(headless=False, args=["--start-maximized"])
            context = await browser.new_context(no_viewport=True)
            page = await context.new_page()
        except Exception as e:
            done_fn(False, f"Lỗi khởi động trình duyệt: {e}")
            return

        alert_info = {"message": None}

        async def handle_dialog(dialog):
            alert_info["message"] = dialog.message
            log_fn(f"  ⚠️  VNPT: {dialog.message}")
            await dialog.accept()

        page.on("dialog", lambda d: asyncio.create_task(handle_dialog(d)))

        done_count = 0
        skip_count = 0
        fail_count = 0

        try:
            for idx, receipt in enumerate(receipts):
                ma_bien_lai = receipt.get("Mã biên lai", "").strip()
                ma_tra_cuu  = receipt.get("Mã tra cứu", "").strip()
                stt         = receipt.get("STT", str(idx + 1))

                if not ma_bien_lai or not ma_tra_cuu:
                    continue

                safe_bl  = ma_bien_lai.replace("/", "_").replace("\\", "_")
                safe_tc  = ma_tra_cuu.replace("/", "_").replace("\\", "_")
                filename = f"{safe_bl}_{safe_tc}.pdf"
                pdf_path = os.path.join(PDF_FOLDER, filename)

                progress_fn(idx + 1, total)

                if os.path.exists(pdf_path):
                    log_fn(f"[{idx+1}/{total}] ⏭  Đã tồn tại: {ma_bien_lai}")
                    skip_count += 1
                    continue

                log_fn(f"\n[{idx+1}/{total}] 🔄 STT {stt} – {ma_bien_lai}")

                portal = "https://0106196017.vnpt-invoice.com.vn/HomeNoLogin/Index"
                success = False

                for attempt in range(1, 21):
                    if page.is_closed():
                        log_fn("❌ Trình duyệt đã đóng.")
                        done_fn(False, "Trình duyệt bị đóng.")
                        return

                    alert_info["message"] = None
                    try:
                        if page.url != portal:
                            await page.goto(portal)
                        elif attempt > 1:
                            await page.reload()

                        await page.wait_for_selector("#strNo", timeout=10000)
                        await page.fill("#strNo", ma_bien_lai)
                        await page.fill("#cusCode", ma_tra_cuu)

                        captcha_img = page.locator("img[src*='/Captcha/Show']")
                        await captcha_img.wait_for(timeout=5000)
                        await asyncio.sleep(0.25)
                        captcha_bytes = await captcha_img.screenshot()

                        raw = ocr.classification(captcha_bytes)
                        captcha_text = "".join(c for c in raw if c.isdigit())

                        if len(captcha_text) != 4:
                            log_fn(f"  ↩ Thử {attempt}/20: '{raw}' – không đủ 4 số, đổi captcha…")
                            continue

                        log_fn(f"  🔢 Thử {attempt}/20: Captcha = {captcha_text}")
                        await page.fill("#captch", captcha_text)
                        await page.click("input[value='Tìm kiếm']")

                        tai_btn = page.locator("text=Tải")
                        is_visible = False
                        for _ in range(6):
                            if page.is_closed():
                                done_fn(False, "Trình duyệt bị đóng.")
                                return
                            if await tai_btn.is_visible(timeout=100):
                                is_visible = True
                                break
                            if alert_info["message"]:
                                break
                            await asyncio.sleep(0.5)

                        if is_visible:
                            log_fn(f"  ⬇️  Captcha đúng! Đang tải PDF…")
                            async with page.expect_download(timeout=10000) as dl_info:
                                await tai_btn.click()
                            dl = await dl_info.value
                            await dl.save_as(pdf_path)
                            log_fn(f"  ✅ Lưu: {filename}")
                            success = True
                            done_count += 1
                            break

                        if alert_info["message"]:
                            msg = alert_info["message"].lower()
                            if any(k in msg for k in ("không tìm thấy", "không tồn tại", "sai thông tin")):
                                log_fn(f"  ⚠️  Hệ thống báo không tồn tại. Bỏ qua.")
                                skip_count += 1
                                success = True
                                break
                            log_fn(f"  ↩ Sai captcha, thử lại…")

                    except Error as e:
                        if "closed" in str(e).lower():
                            done_fn(False, "Trình duyệt bị đóng.")
                            return
                        raise
                    except Exception as e:
                        log_fn(f"  ⚠️  Lỗi: {e}. Thử lại…")
                        await asyncio.sleep(1)

                if not success:
                    log_fn(f"  ❌ Thất bại sau 20 lần: {ma_bien_lai}")
                    fail_count += 1

        except Error as e:
            if "closed" not in str(e).lower():
                raise
        finally:
            try:
                await browser.close()
            except Exception:
                pass

        progress_fn(total, total)
        summary = (
            f"Hoàn thành!\n"
            f"✅ Tải thành công: {done_count}\n"
            f"⏭  Đã tồn tại / bỏ qua: {skip_count}\n"
            f"❌ Thất bại: {fail_count}"
        )
        log_fn(f"\n{'='*48}\n{summary}")
        done_fn(True, summary)
