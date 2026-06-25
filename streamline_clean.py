import csv
import re
import os

CSV_FILE = "scraped_companies_catalog.csv"
CLEAN_CSV = "cleaned_companies_catalog.csv"

COUNTRY_LIST = [
    "Egypt", "Russia", "Poland", "India", "Turkey", "Brazil", "Peru", "Iran", "Romania", 
    "Vietnam", "Thailand", "Korea", "Japan", "North America", "Central/South America", 
    "Western Europe", "Eastern Europe", "Australasia", "Asia", "Middle East", "Africa"
]

# The Finalized Master Keywords Layout Configuration
KEYWORD_MAPPING = {
    "CONVEYOR": ["conveyor", "belt", "roller", "chain", "flexible conveyor chain", "conveyor supporting roller", "conveyor connecting piece", "conveying system", "handling"],
    "PACKAGING": ["packaging", "packing", "pack", "pouch", "bagging", "wrapping", "form-fill-seal", "automatic packaging machine"],
    "SEALING": ["sealer", "sealing", "band sealer", "carton sealer", "l bar sealer", "side sealer"],
    "FILLING": ["filling", "bottling", "dosing", "pouring"],
    "CAPPING": ["capping", "capping machine", "lidder", "screwing"],
    "LABELING": ["labeling", "labelling", "sticker", "applicator"],
    "CODING & PRINTING": ["coding", "coder", "printing", "inkjet", "inkjet coder", "thermal transfer overprinter", "marking"],
    "VACUUM & SHRINKING": ["vacuum", "vacuum packaging machine", "vacuum sealer", "gas flushing", "shrinking", "shrink", "shrink packing machine", "shrinking packaging machine", "shrink wrapping"],
    "STRAPPING": ["strapping", "bundling", "tying"],
    "PALLETIZING": ["palletizer", "palletizing", "pallet", "stacking", "depalletizer"],
    "METAL DETECTOR": ["metal detector", "metal detect", "detector"],
    "X-RAY": ["x-ray", "xray", "x-ray inspection"],
    "CHECKWEIGHER": ["weighter", "weighing", "checkweigher", "automatic checkweigher", "linear electronic weighter", "combination weighter"],
    "INSPECTION": ["inspection", "detector", "sensor", "metal detector", "x-ray", "x-ray inspection", "sorting", "vision sensor", "quality inspection", "weighter", "weighing", "checkweigher"],
    "PROCESSING": ["processing", "extrusion", "extrusion machinery", "spinning", "spinning equipment", "cutter", "slicer", "blending", "homogenizer"]
}

def clean_and_consolidate(text):
    if not text or "Skipped:" in text or "No description provided" in text:
        return "No description provided.", "OTHER", "N/A", "N/A", "N/A", "N/A"
        
    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    contact_email = emails[0] if emails else "N/A"
    
    markets = []
    for country in COUNTRY_LIST:
        if re.search(r'\b' + re.escape(country) + r'\b', text, re.IGNORECASE):
            if country not in markets:
                markets.append(country)
    distribution = ", ".join(markets) if markets else "N/A"
    
    cat_match = re.search(r'Main Product Categories:\s*(.*)', text, re.IGNORECASE)
    reg_match = re.search(r'Countries & Regions\s*:\s*(.*)', text, re.IGNORECASE)
    category = cat_match.group(1).split('\n')[0].strip() if cat_match else "N/A"
    region = reg_match.group(1).split('\n')[0].strip() if reg_match else "N/A"

    matched_masters = []
    lower_text = text.lower()
    for master_kw, variations in KEYWORD_MAPPING.items():
        for var in variations:
            if var in lower_text:
                if master_kw not in matched_masters:
                    matched_masters.append(master_kw)
                    break
                    
    # Assign OTHER tag if company has absolutely zero matching keywords from bank
    keywords_str = ", ".join(matched_masters) if matched_masters else "OTHER"

    cleaned = re.sub(r'.*?Countries & Regions\s*:\s*.*?\n', '', text, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r'Location\n.*?Main Products:\n.*?\n', '', cleaned, flags=re.DOTALL)
    cleaned = re.sub(r'Expand\nFeatured Products.*', '', cleaned, flags=re.DOTALL)
    cleaned = re.sub(r'Enquiry to the Supplier.*', '', cleaned, flags=re.DOTALL)
    
    fluff_patterns = [
        r'adhere to the struggle and innovation', r'focus on customer experience', 
        r'to create an intelligent global eco-extrusion equipment chain',
        r'always put the interests of customers first', r'firmly believe that: the success of customers, is our future',
        r'hard work and innovation is the spirit', r'excellent quality, perfect as one is the quality policy',
        r'being honest with others is the core concept', r'century-old', r'win a high reputation',
        r'looking forward to cooperating with you!', r'earn customers’ trust deeply',
        r'quality based and service first', r'with a group of experienced sales personnel'
    ]
    for pattern in fluff_patterns:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)

    lines = [line.strip() for line in cleaned.split('\n') if line.strip()]
    filtered_lines = []
    for line in lines:
        if any(bad in line.lower() for bad in ["supplier：", "message:", "email：", "get code", "submit", "product count", "competitive advantage:", "hall:", "booth:"]):
            continue
        filtered_lines.append(line)
        
    clean_intro = " ".join(filtered_lines).strip()
    clean_intro = re.sub(r'\s+', ' ', clean_intro)
    
    if not clean_intro or len(clean_intro) < 15:
        clean_intro = "No technical profile summary provided."

    return clean_intro, keywords_str, category, region, contact_email, distribution

if not os.path.exists(CSV_FILE):
    print(f"Error: Missing '{CSV_FILE}'")
    exit()

with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
    reader = csv.reader(f)
    old_headers = next(reader)
    rows = list(reader)

final_headers = ['Company Name', 'Image 1 Path', 'Image 2 Path', 'Image 3 Path', 'Category', 'Region', 'Contacts', 'Distribution', 'Keywords', 'Full Profile Text']
h_old = {name: i for i, name in enumerate(old_headers)}

print("Regenerating advanced master system keywords dataset...")

new_dataset_rows = []
for row in rows:
    while len(row) < len(old_headers):
        row.append('')
        
    comp_name = row[h_old['Company Name']].strip()
    raw_text = row[h_old['Full Profile Text']]
    
    if comp_name.startswith('http'):
        domain_match = re.search(r'://([^.]+)\.', comp_name)
        if domain_match:
            comp_name = domain_match.group(1).upper() + " (ALIBABA PROFILE)"

    profile_desc, keywords, cat, reg, email, dist = clean_and_consolidate(raw_text)
    
    new_row = [comp_name, row[h_old['Image 1 Path']], row[h_old['Image 2 Path']], row[h_old['Image 3 Path']], cat, reg, email, dist, keywords, profile_desc]
    new_dataset_rows.append(new_row)

with open(CLEAN_CSV, mode='w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(final_headers)
    writer.writerows(new_dataset_rows)

print("[✓] Processing success! Run build_gallery.py next.")