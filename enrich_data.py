import csv
import os
import random
import time
from playwright.sync_api import sync_playwright

# ============================================================
#  SAFE BATCH SETTINGS
# ============================================================
BATCH_SIZE = 50      # Process 50 valid companies at a time, then pause safely
MIN_DELAY = 6.0      # Minimum seconds to read a detail page (Looks human)
MAX_DELAY = 12.0     # Maximum seconds to read a detail page
# ============================================================

CSV_FILE = "scraped_companies_catalog.csv"

def human_delay(min_s=MIN_DELAY, max_s=MAX_DELAY):
    time.sleep(random.uniform(min_s, max_s))

def enrich_catalog():
    if not os.path.exists(CSV_FILE):
        print(f"Error: Can't find '{CSV_FILE}' in this folder.")
        return

    # Read existing rows to see what we have
    with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        headers = next(reader)
        rows = list(reader)

    # Ensure our new column headers exist in the CSV structure
    new_headers = ['Business Type', 'Main Products List', 'Official Website', 'Full Profile Text']
    for h in new_headers:
        if h not in headers:
            headers.append(h)

    # Map header names to positions
    h_idx = {name: i for i, name in enumerate(headers)}

    with sync_playwright() as p:
        print("\nHooking into your live Brave browser window...")
        try:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.pages[0]
        except Exception as e:
            print(f"[!] Connection Error: Make sure Brave was launched via CMD first. Details: {e}")
            return

        print(f"Connected successfully! Active Page: '{page.title()}'")
        print(f"Starting deep-dive batch optimization ({BATCH_SIZE} targets max)...")

        processed_this_run = 0

        # Scan the current page cards to get live matching elements
        cards = page.query_selector_all('.exhibitor-card')
        
        for row in rows:
            if processed_this_run >= BATCH_SIZE:
                print(f"\n[✓] Finished processing batch size limit of {BATCH_SIZE} companies.")
                break

            # Pad rows to fit new columns if necessary
            while len(row) < len(headers):
                row.append('')

            company_name = row[0].strip()

            # Skip if we already scraped this company in a previous run
            if row[h_idx['Full Profile Text']] != '':
                continue

            # Find matching card on the screen to perform action
            matching_card = None
            for card in cards:
                name_el = card.query_selector('.company-name')
                if name_el and name_el.inner_text().strip().upper() == company_name.upper():
                    matching_card = card
                    break

            if matching_card:
                # Direct Action: Skip the surface guesswork and open every profile!
                view_more_btn = matching_card.query_selector('button.detail-button')
                if view_more_btn:
                    print(f"\n[*] Deep diving [{processed_this_run+1}/{BATCH_SIZE}]: {company_name[:40]}...")
                    
                    try:
                        # Human click behavior
                        view_more_btn.scroll_into_view_if_needed()
                        time.sleep(random.uniform(0.3, 0.8))
                        
                        # We use a popup catcher context since clicking opens a fresh browser tab
                        with context.expect_page(timeout=15000) as new_page_info:
                            view_more_btn.click()
                        detail_page = new_page_info.value
                        
                        # Wait for inner body tags to load inside the detail tab safely
                        detail_page.wait_for_load_state('domcontentloaded')
                        human_delay(2, 4)

                        # 1. Extract Business Type
                        biz_type = "N/A"
                        type_label = detail_page.query_selector("text=Business Type:")
                        if type_label:
                            # Pull text from parent cell block container structure
                            biz_type = detail_page.evaluate("el => el.parentElement.innerText", type_label)
                            biz_type = biz_type.replace("Business Type:", "").strip()

                        # 2. Extract Main Products text string
                        main_products = "N/A"
                        prod_label = detail_page.query_selector("text=Main Products:")
                        if prod_label:
                            main_products = detail_page.evaluate("el => el.parentElement.innerText", prod_label)
                            main_products = main_products.replace("Main Products:", "").strip()

                        # 3. Extract Official Website URL
                        website_url = "Not Listed"
                        web_label = detail_page.query_selector("text=Website:")
                        if web_label:
                            website_url = detail_page.evaluate("el => el.parentElement.innerText", web_label)
                            website_url = website_url.replace("Website:", "").strip()

                        # 4. Extract Complete un-truncated Company Profile text block
                        profile_box = detail_page.query_selector('.company-description')
                        if not profile_box:
                            # Fallback selector mapping for alternative layouts seen in screenshots
                            profile_box = detail_page.query_selector('div:has-text("Company Introduction")')
                        
                        full_profile = profile_box.inner_text().strip() if profile_box else "No description provided."
                        # Clean up formatting artifact prefixes
                        full_profile = full_profile.replace("Company Introduction", "").strip()

                        # Assign to row layout arrays
                        row[h_idx['Business Type']] = biz_type
                        row[h_idx['Main Products List']] = main_products
                        row[h_idx['Official Website']] = website_url
                        row[h_idx['Full Profile Text']] = full_profile

                        print(f"    -> Extracted Profile Size: {len(full_profile)} characters.")
                        print(f"    -> Extracted Website: {website_url}")

                        processed_this_run += 1

                        # Clean up footprints: close the detail tab to keep browser performance high
                        detail_page.close()

                    except Exception as err:
                        print(f"    [!] Error opening or extraction detail profile tab: {err}")
                    
                    # Generous human reading time pacing modifier to mask active scraper scripts
                    human_delay()

        # Overwrite file with newly injected structural entries immediately 
        with open(CSV_FILE, mode='w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)

    print("\n[✓] Master Spreadsheet update operations finalized successfully.")

if __name__ == '__main__':
    enrich_catalog()