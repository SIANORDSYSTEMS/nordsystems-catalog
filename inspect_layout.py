import csv
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    print("Connecting to Brave to inspect the page layout...")
    try:
        browser = p.chromium.connect_over_cdp("http://localhost:9222")
        context = browser.contexts[0]
        page = context.pages[0]
    except Exception as e:
        print(f"[!] Connect Error: Make sure Brave is running via CMD. Details: {e}")
        exit()

    print(f"Connected! Inspecting elements on: '{page.title()}'\n")
    
    # 1. Let's look at the first exhibitor card on the main page
    card = page.query_selector('.exhibitor-card')
    if card:
        print("--- MAIN SCREEN CARD HTML SNIPPET ---")
        print(card.inner_html()[:600])
        print("\n" + "="*40 + "\n")
        
        # 2. Let's simulate clicking it to see what the detail selectors look like internally
        view_more_btn = card.query_selector('button.detail-button')
        if view_more_btn:
            with context.expect_page(timeout=10000) as new_page_info:
                view_more_btn.click()
            detail_page = new_page_info.value
            detail_page.wait_for_load_state('domcontentloaded')
            
            print("--- DETAIL SCREEN OBJECT INSPECTION ---")
            # Let's find all text blocks or specific divs to see where the real profile paragraph hides
            paragraphs = detail_page.query_selector_all('p, div')
            found_count = 0
            for p_el in paragraphs:
                txt = p_el.inner_text().strip()
                if len(txt) > 100 and "Enquiry" not in txt and "Location" not in txt:
                    print(f"[Block Found]: {txt[:200]}...\n")
                    found_count += 1
                    if found_count >= 3: break
            
            # Let's see how they store the website or shop link
            links = detail_page.query_selector_all('a')
            print("--- LINKS FOUND ON DETAIL PAGE ---")
            for link in links:
                href = link.get_attribute('href')
                link_txt = link.inner_text().strip()
                if href and ('http' in href or 'www' in href or 'shop' in href or 'supplier' in href):
                    print(f"Link Text: '{link_txt}' -> URL: {href}")
            
            detail_page.close()
    else:
        print("[!] Could not find any exhibitor cards on the current screen. Make sure you are on the list page!")