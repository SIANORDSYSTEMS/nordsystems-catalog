import csv
with open("scraped_companies_catalog.csv", mode='r', encoding='utf-8-sig') as f:
    reader = csv.reader(f)
    headers = next(reader)
    rows = list(reader)

print("--- FILE STATUS ---")
print(f"Total companies found in list: {len(rows)}")
print(f"Current columns: {headers}")

# Check how many have data vs how many are empty
empty_count = 0
filled_count = 0
for r in rows:
    # Check the last column (Full Profile Text)
    if len(r) < len(headers) or r[-1].strip() == "":
        empty_count += 1
    else:
        filled_count += 1

print(f"Companies successfully completed: {filled_count}")
print(f"Companies still waiting to be scraped: {empty_count}")