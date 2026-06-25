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

print("[*] Activating Pure-Name Silver/Black Hardware Harvester...")
try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("[✓] Connected to live browser session.")
except Exception as e:
    print(f"[!] Connection failed. Ensure Brave is running on port 9222. Details: {e}")
    exit()

# Aggressive filtering to completely skip non-hardware assets
BAD_WORDS = ['logo', 'icon', 'avatar', 'sign', 'profile', 'banner', 'holding', 'person', 'face', 'user', 'badge', 'text', 'vector', 'cert', 'certificate', 'office']

with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    headers = reader.fieldnames
    rows = list(reader)

processed_counter = 0

try:
    for idx, row in enumerate(rows):
        raw_name = row['Company Name'].strip().replace('\u200c', '')
        img1 = row.get('Image 1 Path', '')
        
        # Targets empty slots AND completely rewrites any old batch pictures to clean them up
        if not img1 or img1.strip() == "" or any(p in img1 for p in ["thumb", "crisp", "real", "clean"]):
            print(f"\n[{processed_counter + 1}] Upgrading Card Sourcing: '{raw_name}'")
            
            # Strip out legal extensions to get the raw core brand name
            clean_name = raw_name
            suffixes = [r'\bCO\.,\s*LTD\b', r'\bCo\.,\s*Ltd\b', r'\bco\.,\s*ltd\b', r'\bCO\b', r'\bLTD\b', r'\bLtd\b', r'\bLLC\b', r'\bCORPORATION\b', r'\bCorporation\b', r'\bSHARES\b']
            for s in suffixes:
                clean_name = re.sub(s, '', clean_name, flags=re.IGNORECASE)
            clean_name = clean_name.strip().rstrip(',').rstrip('.').strip()
            
            # --- THE CLEAN-NAME FIX ---
            # Search strictly for the raw company brand name in exact quotes
            query = f'"{clean_name}"'
            
            # &tbs=ic:specific,isc:white keeps Google locked entirely to white/light grey background spaces
            search_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}&tbm=isch&tbs=ic:specific,isc:white"
            
            try:
                driver.get(search_url)
                
                # Dynamic delay pacing to protect your VPN connection nodes
                sleep_time = random.uniform(16.0, 30.0)
                print(f"    -> Analyzing search field... holding for {sleep_time:.2f}s...")
                time.sleep(sleep_time)
                
                # Check for puzzle screens
                body_text = driver.find_element(By.TAG_NAME, "body").text.lower()
                if "solve the puzzle" in body_text or "not a robot" in body_text:
                    print("\n[!] CAPTCHA wall hit! Please solve it manually inside Brave...")
                    while "solve the puzzle" in driver.find_element(By.TAG_NAME, "body").text.lower() or "not a robot" in driver.find_element(By.TAG_NAME, "body").text.lower():
                        time.sleep(3)
                    print("[✓] Cleared! Continuing layout analysis...")
                
                # Force look at the actual search result frames only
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
                        # Click the image card box to trigger Google's panel view
                        driver.execute_script("arguments[0].click();", main_item)
                        time.sleep(1.5)
                        
                        clean_filename = re.sub(r'[^A-Za-z0-9]', '_', clean_name)[:20]
                        local_img_path = f"{IMAGE_DIR}/{clean_filename}_pure_{slot_idx+1}.jpg"
                        
                        # Snap a clean layout shot of the image target box
                        main_item.screenshot(local_img_path)
                        row[img_keys[slot_idx]] = local_img_path
                        print(f"    [✓] High-Contrast Hardware Asset Saved Slot {slot_idx+1}: {local_img_path}")
                        slots_filled += 1
                    except Exception as click_err:
                        print(f"    [!] Panel view handling exception on slot {slot_idx+1}: {click_err}")
                
                if slots_filled > 0:
                    processed_counter += 1
                
                # Save data back to spreadsheet instantly row-by-row
                with open(FINAL_CSV, mode='w', encoding='utf-8-sig', newline='') as f_out:
                    writer = csv.DictWriter(f_out, fieldnames=headers)
                    writer.writeheader()
                    writer.writerows(rows)
                    
            except Exception as inner_err:
                print(f"    [!] Skipping row loop window: {inner_err}")
                time.sleep(4)

except KeyboardInterrupt:
    print("\n[!] Image harvesting sequence safely paused by user.")

print(f"\n[✓] Completed pass! Overwrote and upgraded data fields across {processed_counter} records.")