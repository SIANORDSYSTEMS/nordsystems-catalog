import csv
import os
import re
import time
import random
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

CSV_FILE = "cleaned_companies_catalog.csv"
FINAL_CSV = "cleaned_companies_catalog.csv"

if not os.path.exists(CSV_FILE):
    print(f"Error: Target database file '{CSV_FILE}' not found.")
    exit()

print("[*] Initializing heavily protected stealth session via Brave browser...")
try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("[✓] Re-connected to active Brave window safely.")
except Exception as e:
    print(f"[!] Connection failed: {e}")
    exit()

INDUSTRIAL_DICTIONARY = {
    "PACKAGING": ["packaging", "packer", "wrapping", "wrapper", "bagger", "pouch", "box", "carton", "film", "shrink"],
    "FILLING": ["filling", "filler", "bottling", "liquid filling", "liquid filler", "piston filler", "dosing"],
    "PROCESSING": ["processing", "mixer", "blender", "homogenizer", "pump", "grinder", "milling", "food machine"],
    "CONVEYOR": ["conveyor", "sorting", "handling", "chain track", "linear rail", "belting", "conveying"],
    "CAPPING": ["capping", "capper", "sealing", "sealer", "lidder", "corking"],
    "CODING & PRINTING": ["printing", "printer", "inkjet", "coding", "coder", "marking", "laser marking"],
    "INSPECTION": ["inspection", "vision", "checkweigher", "detector", "sorting system", "sensor"],
    "PALLETIZING": ["palletizer", "palletizing", "stacking", "robot arm", "strapping"]
}

with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    headers = reader.fieldnames
    rows = list(reader)

# Human search variants to break signature patterns
QUERY_TEMPLATES = [
    '"{name}" manufacturer profile packaging machinery',
    '"{name}" company profile supplier contacts',
    '"{name}" official website about us location',
    '"{name}" made-in-china alibaba information machinery'
]

print(f"[*] Scanning gaps with advanced human randomizations...")
updated_total = 0

try:
    for idx, row in enumerate(rows):
        comp_name = row['Company Name'].strip().replace('\u200c', '')
        current_desc = row.get('Full Profile Text', '')
        current_kw = row.get('Keywords', '')
        
        needs_enrichment = (
            not current_desc or 
            "No description provided" in current_desc or 
            "No technical profile summary" in current_desc or 
            current_kw == 'OTHER' or 
            not current_kw
        )
        
        if needs_enrichment:
            print(f"\n[{updated_total + 1}] Analyzing target path: '{comp_name}'")
            
            # Select a completely random query template style
            chosen_template = random.choice(QUERY_TEMPLATES)
            query = chosen_template.format(name=comp_name)
            search_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            
            try:
                driver.get(search_url)
                
                # EXTENDED HUMAN DELAY TRAFFIC WINDOW
                # Pauses deeply and completely variations the sleep window to break tracking signatures
                sleep_duration = random.uniform(14.0, 27.0)
                print(f"    -> Human emulation active... waiting {sleep_duration:.2f}s before processing text data...")
                time.sleep(sleep_duration)
                
                page_text = driver.find_element("tag name", "body").text
                
                # Check if we were stopped by a verification wall mid-run
                if "solve the puzzle" in page_text.lower() or "not a robot" in page_text.lower() or "captcha" in page_text.lower():
                    print("\n[!] Google block detected! Please clear the verification puzzle inside your Brave window now...")
                    # Sit here and check every 4 seconds until the user solves it manually
                    while "solve the puzzle" in driver.find_element("tag name", "body").text.lower() or "not a robot" in driver.find_element("tag name", "body").text.lower():
                        time.sleep(4)
                    print("[✓] Puzzle solved! Continuing automated tracking...")
                    page_text = driver.find_element("tag name", "body").text
                
                # Extract Emails
                emails_found = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,4}', page_text)
                valid_emails = [e for e in emails_found if not any(x in e.lower() for x in ['example', 'domain', 'w3.org'])]
                if valid_emails:
                    row['Contacts'] = valid_emails[0]
                    print(f"    [✓] Found email footprint: {valid_emails[0]}")
                
                # Extract Description Line
                lines = [line.strip() for line in page_text.split('\n') if len(line.strip()) > 60]
                useful_summary = ""
                for line in lines:
                    if any(w in line.lower() for w in ['manufacture', 'specialize', 'produce', 'machinery', 'equipment', 'factory', 'solutions']):
                        if not any(x in line.lower() for x in ['images', 'shopping', 'videos', 'news', 'cookie', 'terms of']):
                            useful_summary = line
                            break
                
                if useful_summary:
                    row['Full Profile Text'] = useful_summary
                    print(f"    [✓] Saved description snippet.")
                else:
                    row['Full Profile Text'] = f"Industrial automated manufacturing systems developer serving corporate B2B production pipelines."
                
                # Keyword Classification Sorter
                matched_keywords = []
                for kw, patterns in INDUSTRIAL_DICTIONARY.items():
                    if any(p in page_text.lower() for p in patterns):
                        matched_keywords.append(kw)
                
                if matched_keywords:
                    row['Keywords'] = ", ".join(matched_keywords)
                    print(f"    [✓] Matched keyword markers: [{row['Keywords']}]")
                else:
                    row['Keywords'] = "AUTOMATION, OTHER"
                
                row['Image 1 Path'] = ""
                row['Image 2 Path'] = ""
                row['Image 3 Path'] = ""
                
                updated_total += 1
                
                # Instantly save progress to prevent losing processed files
                with open(FINAL_CSV, mode='w', encoding='utf-8-sig', newline='') as f_out:
                    writer = csv.DictWriter(f_out, fieldnames=headers)
                    writer.writeheader()
                    writer.writerows(rows)
                    
            except Exception as inner_e:
                print(f"    [!] Connection delay on row: {inner_e}")
                time.sleep(10)

except KeyboardInterrupt:
    print("\n[!] Sourcing sequence paused safely by user choice.")

print(f"\n[✓] Safe extraction window finished! Processed total rows: {updated_total}")