import os
import re
import time
import csv
import random
from playwright.sync_api import sync_playwright

# ============================================================
#  SETTINGS (Generous, safe delay timers as requested!)
# ============================================================
MIN_DELAY = 3.0
MAX_DELAY = 6.0
PAGE_DELAY = 5.0

OUTPUT_DIR = "propak_images"
CSV_FILE = "scraped_companies_catalog.csv"
# ============================================================

def human_delay(min_s=MIN_DELAY, max_s=MAX_DELAY):
    time.sleep(random.uniform(min_s, max_s))

def clean_filename(name):
    name = name.strip()
    name = re.sub(r'[\\/*?:"<>|]', '', name)
    name = re.sub(r'\s+', '_', name)
    return name[:60]

def download_image(page, url, filepath):
    try:
        time.sleep(random.uniform(1.0, 2.5))
        response = page.request.get(
            url,
            timeout=20000,
            headers={
                'Referer': 'https://www.en-sjgle.com/',
                'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
            }
        )
        if response.ok:
            with open(filepath, 'wb') as f:
                f.write(response.body())
            return True
    except Exception as e:
        print(f"    Download error: {e}")
    return False

def human_scroll(page):
    height = page.evaluate("document.body.scrollHeight")
    steps = random.randint(8, 12)
    for i in range(steps):
        scroll_to = int(height * (i + 1) / steps)
        page.evaluate(f"window.scrollTo(0, {scroll_to})")
        time.sleep(random.uniform(0.6, 1.5))
    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(1.0)

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    csv_exists = os.path.exists(CSV_FILE)
    csv_f = open(CSV_FILE, mode='a', encoding='utf-8-sig', newline='')
    csv_writer = csv.writer(csv_f)
    if not csv_exists:
        csv_writer.writerow(['Company Name', 'Image 1 Path', 'Image 2 Path', 'Image 3 Path'])

    with sync_playwright() as p:
        print("\nConnecting to your live Brave browser window...")
        try:
            # Connect directly to your open Brave window via port 9222
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.pages[0]
        except Exception as e:
            print(f"[!] Error: Could not connect to Brave. Make sure Brave was launched via CMD first. Details: {e}")
            return

        print(f"Successfully connected! Current page title: '{page.title()}'")
        print("Please make sure you are actively looking at the ProPak listing page in Brave.")
        human_delay(3, 4)

        print("Switching to 50 items per page...")
        try:
            dropdowns = page.query_selector_all('.n-base-selection')
            if len(dropdowns) >= 2:
                dropdowns[1].click()
                human_delay(1.5, 2.5)
                options = page.query_selector_all('.n-base-select-option__content')
                for opt in options:
                    if '50' in (opt.inner_text() or ''):
                        opt.click()
                        break
                print("Successfully switched to 50 per page.")
                human_delay(4, 6)
        except Exception as e:
            print(f"Could not change items per page automatically: {e}. (If you already switched it manually, that is fine!)")

        page_num = 1
        total_companies_processed = 0

        while True:
            print(f"\n--- Scanning Page {page_num} ---")
            human_scroll(page)
            human_delay(3, 5)

            cards = page.query_selector_all('.exhibitor-card')
            print(f"Found {len(cards)} company cards on this page.")

            if not cards:
                print("No company cards detected. Stopping script.")
                break

            for card in cards:
                name_el = card.query_selector('.company-name')
                if not name_el:
                    continue
                company_name = name_el.inner_text().strip()
                clean_name = clean_filename(company_name)
                
                img_elements = card.query_selector_all('.product-list img.product-image')
                
                img_urls = []
                for img in img_elements:
                    src = img.get_attribute('src')
                    if src and ('/product/' in src or 'sjglecom.oss' in src):
                        img_urls.append(src)

                img_urls = img_urls[:3]
                
                print(f"[{total_companies_processed + 1}] {company_name[:40]}... ({len(img_urls)} product images found)")

                downloaded_paths = []
                for idx, url in enumerate(img_urls, start=1):
                    ext = url.split('.')[-1].split('?')[0].lower()
                    if ext not in ['jpg', 'jpeg', 'png', 'webp']:
                        ext = 'jpg'
                    
                    filename = f"{clean_name}_{idx}.{ext}"
                    filepath = os.path.join(OUTPUT_DIR, filename)

                    if os.path.exists(filepath):
                        downloaded_paths.append(filepath)
                        continue

                    if download_image(page, url, filepath):
                        downloaded_paths.append(filepath)
                        print(f"    -> Saved image {idx}")
                    else:
                        downloaded_paths.append("FAILED")
                    
                    human_delay()

                while len(downloaded_paths) < 3:
                    downloaded_paths.append("N/A")

                csv_writer.writerow([company_name] + downloaded_paths)
                csv_f.flush()
                
                total_companies_processed += 1
                human_delay(1.5, 3.5) # Safe breather between companies

            # Click Next Page
            next_btns = page.query_selector_all('.n-pagination-item--button')
            if len(next_btns) >= 2:
                next_btn = next_btns[1]
                classes = next_btn.get_attribute('class') or ''
                if 'disabled' in classes:
                    print("\nLast page reached.")
                    break
                
                box = next_btn.bounding_box()
                if box:
                    page.mouse.move(
                        box['x'] + box['width']/2 + random.uniform(-3, 3),
                        box['y'] + box['height']/2 + random.uniform(-3, 3)
                    )
                    human_delay(0.5, 1.2)
                
                print("Moving to next page...")
                next_btn.click()
                page_num += 1
                human_delay(PAGE_DELAY, PAGE_DELAY + 3)
            else:
                print("\nPagination buttons not found.")
                break

    csv_f.close()
    print(f"\nFinished! Total companies cataloged: {total_companies_processed}")

if __name__ == '__main__':
    main()