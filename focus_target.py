import csv
import os
import re
import time
import random
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

CSV_FILE = "cleaned_companies_catalog.csv"
FINAL_CSV = "cleaned_companies_catalog.csv"
IMAGE_DIR = "propak_images"

if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

# The 4 specific target companies you want to pull images for right now
TARGET_COMPANIES = [
    "GUANGZHOU V-PACK INDUSTRY CORPORATION LIMITED",
    "SHANGHAI DONGHUA HIGH PRESSURE HOMOGENIZER FACTORY",
    "SHANDONG EMPOWER PACKAGING",
    "ANRITSU"
]

print("[*] Launching High-Focus Image Harvester for Selected Manufacturers...")
try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("[✓] Connected to live browser session.")
except Exception as e:
    print(f"[!] Connection failed. Make sure Brave is open on port 9222.\nDetails: {e}")
    exit()

BAD_WORDS = ['logo', 'icon', 'avatar', 'sign', 'profile', 'banner', 'holding', 'person', 'face', 'user', 'badge', 'text', 'vector', 'cert', 'office']

# Load the current master database rows to update them inline
if os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        rows = list(reader)
else:
    print(f"[!] Database file '{CSV_FILE}' not found. Progress cannot be mapped to the catalog.")
    exit()

processed_counter = 0

try:
    for target_name in TARGET_COMPANIES:
        # Locate the exact row in your existing spreadsheet matching this company name
        target_row = next((row for row in rows if row['Company Name'].strip().replace('\u200c', '').upper() == target_name.upper()), None)
        
        if not target_row:
            print(f"[!] Warning: '{target_name}' was not found in your spreadsheet rows. Skipping...")
            continue
            
        print(f"\n[{processed_counter + 1}/4] Processing Target: '{target_name}'")
        
        # Clean formal legal corporate extensions to uncover the raw brand layout
        clean_name = target_name
        suffixes = [
            r'\bCO\.,\s*LTD\b', r'\bCo\.,\s*Ltd\b', r'\bco\.,\s*ltd\b', 
            r'\bCO\b', r'\bLTD\b', r'\bLtd\b', r'\bLLC\b', 
            r'\bCORPORATION\b', r'\bCorporation\b', r'\bFACTORY\b', r'\bFactory\b'
        ]
        for s in suffixes:
            clean_name = re.sub(s, '', clean_name, flags=re.IGNORECASE)
        clean_name = clean_name.strip().rstrip(',').rstrip('.').strip()
        
        # Search strictly for the brand name in quotes using the white background color layout signature
        query = f'"{clean_name}"'
        search_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}&tbm=isch&tbs=ic:specific,isc:white"
        
        try:
            driver.get(search_url)
            
            # Focused fast-pacing delay since we are only running 4 requests total
            sleep_time = random.uniform(6.0, 10.0)
            print(f"    -> Analyzing white-balance results... holding {sleep_time:.2f}s...")
            time.sleep(sleep_time)
            
            # Verify CAPTCHA check
            body_text = driver.find_element(By.TAG_NAME, "body").text.lower()
            if "solve the puzzle" in body_text or "not a robot" in body_text:
                print("\n[!] CAPTCHA hit! Please clear it manually in Brave...")
                while "solve the puzzle" in driver.find_element(By.TAG_NAME, "body").text.lower() or "not a robot" in driver.find_element(By.TAG_NAME, "body").text.lower():
                    time.sleep(3)
                print("[✓] Cleared! Continuing image processing...")
            
            # Target elements belonging to Google's main search result grid
            main_grid_results = driver.find_elements(By.CSS_SELECTOR, "div[data-ri]")
            
            valid_elements = []
            for item in main_grid_results:
                try:
                    img_inside = item.find_element(By.TAG_NAME, "img")
                    src = img_inside.get_attribute("src")
                    alt = img_inside.get_attribute("alt") or ""
                    
                    combined = (src + " " + alt).lower()
                    if any(bad in combined for bad in BAD_WORDS):
                        continue
                        
                    valid_elements.append(item)
                except:
                    continue
            
            img_keys = ['Image 1 Path', 'Image 2 Path', 'Image 3 Path']
            slots_filled = 0
            
            for slot_idx, main_item in enumerate(valid_elements[:3]):
                try:
                    # Click item to pull up high-contrast panel preview layout
                    driver.execute_script("arguments[0].click();", main_item)
                    time.sleep(1.2)
                    
                    safe_filename = re.sub(r'[^A-Za-z0-9]', '_', clean_name)[:20]
                    local_img_path = f"{IMAGE_DIR}/{safe_filename}_focus_{slot_idx+1}.jpg"
                    
                    # Screenshot just the clean target container image frame
                    main_item.screenshot(local_img_path)
                    target_row[img_keys[slot_idx]] = local_img_path
                    print(f"    [✓] Saved Asset Slot {slot_idx+1}: {local_img_path}")
                    slots_filled += 1
                except Exception as click_err:
                    print(f"    [!] Panel view exception on slot {slot_idx+1}: {click_err}")
            
            if slots_filled > 0:
                processed_counter += 1
            
            # Write immediately back to database row-by-row
            with open(FINAL_CSV, mode='w', encoding='utf-8-sig', newline='') as f_out:
                writer = csv.DictWriter(f_out, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)
                
        except Exception as inner_err:
            print(f"    [!] Error running item track: {inner_err}")
            time.sleep(2)

except KeyboardInterrupt:
    print("\n[!] Process paused by user choice.")

print(f"\n[✓] High-Focus Run complete! Updated imagery paths for {processed_counter} specific companies.")