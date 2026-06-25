import csv
import json
import os

CSV_FILE = "cleaned_companies_catalog.csv"
HTML_OUTPUT = "visual_catalog.html"

if not os.path.exists(CSV_FILE):
    print(f"Error: Missing '{CSV_FILE}'")
    exit()

print("Re-assembling layout grid with light Nordic auto-reset scrolling...")
companies = []

with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        images = []
        for img_key in ['Image 1 Path', 'Image 2 Path', 'Image 3 Path']:
            img_path = row.get(img_key, '').strip()
            if img_path and img_path.upper() not in ['', 'N/A', 'FAILED', 'NONE']:
                images.append(img_path.replace('\\', '/'))
                
        companies.append({
            "name": row.get("Company Name", "Unknown Company").strip(),
            "images": images,
            "category": row.get("Category", "N/A").strip(),
            "region": row.get("Region", "N/A").strip(),
            "contacts": row.get("Contacts", "N/A").strip(),
            "distribution": row.get("Distribution", "N/A").strip(),
            "keywords": row.get("Keywords", "N/A").strip(),
            "description": row.get("Full Profile Text", "No description provided.").strip()
        })

# Native code template to protect JavaScript brace parameters
html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nord Systems - Partner Directory</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        /* MINIMALIST NORDIC COMPACT DIRECTORY SPECIFICATION SHEET */
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
        body { background-color: #f8fafc; color: #334155; padding-top: 155px; padding-bottom: 2rem; -webkit-font-smoothing: antialiased; }
        
        /* High-Density Sticky Header */
        .sticky-wrapper { position: fixed; top: 0; left: 0; width: 100%; background-color: #ffffff; border-bottom: 1px solid #e2e8f0; z-index: 900; padding: 1rem 2rem; display: flex; flex-direction: column; gap: 0.75rem; }
        .header-main-row { max-width: 1600px; width: 100%; margin: 0 auto; display: flex; align-items: center; justify-content: space-between; position: relative; }
        
        .logo-box { display: flex; align-items: center; min-width: 200px; }
        .corporate-logo { height: 26px; width: auto; object-fit: contain; }
        .fallback-logo-text { font-size: 0.85rem; font-weight: 700; color: #0f172a; letter-spacing: -0.01em; }
        
        .centered-title-box { position: absolute; left: 50%; transform: translateX(-50%); text-align: center; white-space: nowrap; }
        h1 { font-size: 1.1rem; font-weight: 500; color: #0f172a; letter-spacing: 0.06em; text-transform: uppercase; }
        
        .counter-box { min-width: 200px; text-align: right; font-size: 0.75rem; color: #64748b; font-weight: 400; }
        
        .nav-controls-row { max-width: 1600px; width: 100%; margin: 0 auto; display: flex; flex-direction: column; gap: 0.5rem; }
        #searchBar { width: 100%; padding: 0.6rem 1rem; font-size: 0.88rem; background-color: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 4px; color: #334155; outline: none; }
        #searchBar:focus { border-color: #cbd5e1; background-color: #ffffff; }
        
        .filter-menu { display: flex; flex-wrap: wrap; gap: 0.25rem; }
        .filter-btn { padding: 0.3rem 0.6rem; font-size: 0.65rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; background-color: #ffffff; border: 1px solid #e2e8f0; color: #64748b; border-radius: 3px; cursor: pointer; transition: all 0.1s ease; }
        .filter-btn:hover { border-color: #94a3b8; color: #0f172a; }
        .filter-btn.active { background-color: #0f172a; color: #ffffff; border-color: #0f172a; }
        
        /* High-Density Grid System */
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1.25rem; max-width: 1600px; margin: 0 auto; padding: 0 2rem; }
        
        /* Dense Image-Focused Front Cards */
        .card { background-color: #ffffff; border-radius: 4px; border: 1px solid #e2e8f0; overflow: hidden; display: flex; flex-direction: column; height: 370px; transition: border-color 0.15s; }
        .card:hover { border-color: #cbd5e1; }
        
        .image-gallery { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background-color: #e2e8f0; height: 160px; }
        .gallery-img { width: 100%; height: 100%; object-fit: cover; aspect-ratio: 4/3; cursor: zoom-in; transition: opacity 0.15s; }
        .gallery-img:hover { opacity: 0.9; }
        .no-images { grid-column: span 3; display: flex; align-items: center; justify-content: center; color: #94a3b8; font-size: 0.75rem; font-style: italic; height: 100%; background: #f8fafc; }
        
        /* Tightened Content Matrix */
        .card-content { padding: 1rem; display: flex; flex-direction: column; gap: 0.5rem; flex-grow: 1; height: calc(100% - 160px); }
        .company-name { font-size: 0.95rem; font-weight: 600; color: #0f172a; line-height: 1.3; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; height: 38px; }
        
        .card-keywords-box { display: flex; flex-wrap: wrap; gap: 0.25rem; overflow: hidden; height: 60px; align-content: flex-start; }
        .tag { font-size: 0.6rem; background-color: #f8fafc; color: #475569; padding: 0.1rem 0.35rem; border-radius: 2px; text-transform: uppercase; font-weight: 600; border: 1px solid #e2e8f0; letter-spacing: 0.01em; }
        
        .see-details-btn { width: 100%; padding: 0.5rem; background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 4px; color: #475569; font-weight: 600; font-size: 0.75rem; cursor: pointer; text-align: center; margin-top: auto; transition: all 0.1s ease; }
        .see-details-btn:hover { background-color: #f8fafc; border-color: #cbd5e1; color: #0f172a; }
        
        /* Minimalist Modal Setup */
        .modal-overlay { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(15, 23, 42, 0.3); z-index: 1000; align-items: center; justify-content: center; padding: 2rem; }
        .modal-box { background-color: #ffffff; border: 1px solid #cbd5e1; width: 100%; max-width: 700px; max-height: 80vh; border-radius: 4px; overflow-y: auto; padding: 2rem; display: flex; flex-direction: column; gap: 1.25rem; position: relative; box-shadow: 0 4px 20px rgba(0,0,0,0.05); }
        .close-modal { position: absolute; top: 1rem; right: 1rem; background: none; border: none; color: #94a3b8; font-size: 1.4rem; cursor: pointer; }
        .close-modal:hover { color: #0f172a; }
        .modal-title { font-size: 1.15rem; font-weight: 600; color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 0.5rem; padding-right: 2rem; }
        .modal-section { display: flex; flex-direction: column; gap: 0.25rem; }
        .section-label { font-size: 0.65rem; font-weight: 700; text-transform: uppercase; color: #64748b; letter-spacing: 0.05em; }
        .section-value { font-size: 0.88rem; color: #334155; line-height: 1.5; }
        .modal-pills { display: flex; flex-wrap: wrap; gap: 0.25rem; }
        .kw-pill { font-size: 0.65rem; background-color: #f8fafc; color: #334155; padding: 0.15rem 0.45rem; border-radius: 2px; font-weight: 600; text-transform: uppercase; border: 1px solid #e2e8f0; }
        
        /* Full-Screen Minimalist Image Lightbox View */
        .lightbox-overlay { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(255, 255, 255, 0.98); z-index: 2000; align-items: center; justify-content: center; cursor: zoom-out; }
        .lightbox-img { max-width: 90vw; max-height: 90vh; object-fit: contain; border-radius: 2px; }
        
        #noResults { display: none; text-align: center; padding: 6rem; color: #94a3b8; font-size: 1rem; width: 100%; }
    </style>
</head>
<body>

    <div class="sticky-wrapper">
        <div class="header-main-row">
            <div class="logo-box">
                <img class="corporate-logo" src="nord_logo.png" onerror="this.style.display='none'; this.nextElementSibling.style.display='block';" alt="Nord Systems">
                <span class="fallback-logo-text" style="display:none;">NORD SYSTEMS</span>
            </div>
            <div class="centered-title-box">
                <h1>Partner Directory</h1>
            </div>
            <div class="counter-box" id="counter">__COUNT__ Displayed</div>
        </div>
        
        <div class="nav-controls-row">
            <input type="text" id="searchBar" placeholder="Search machine types, corporate profiles, regions..." oninput="handleSearchInput()">
            
            <div class="filter-menu">
                <button class="filter-btn" id="btn_CONVEYOR" onclick="toggleCategoryFilter('CONVEYOR')">Conveyor</button>
                <button class="filter-btn" id="btn_PACKAGING" onclick="toggleCategoryFilter('PACKAGING')">Packaging</button>
                <button class="filter-btn" id="btn_SEALING" onclick="toggleCategoryFilter('SEALING')">Sealing</button>
                <button class="filter-btn" id="btn_FILLING" onclick="toggleCategoryFilter('FILLING')">Filling</button>
                <button class="filter-btn" id="btn_CAPPING" onclick="toggleCategoryFilter('CAPPING')">Capping</button>
                <button class="filter-btn" id="btn_LABELING" onclick="toggleCategoryFilter('LABELING')">Labeling</button>
                <button class="filter-btn" id="btn_CODING_&_PRINTING" onclick="toggleCategoryFilter('CODING & PRINTING')">Coding &amp; Printing</button>
                <button class="filter-btn" id="btn_VACUUM_&_SHRINKING" onclick="toggleCategoryFilter('VACUUM & SHRINKING')">Vacuum &amp; Shrinking</button>
                <button class="filter-btn" id="btn_STRAPPING" onclick="toggleCategoryFilter('STRAPPING')">Strapping</button>
                <button class="filter-btn" id="btn_PALLETIZING" onclick="toggleCategoryFilter('PALLETIZING')">Palletizing</button>
                <button class="filter-btn" id="btn_METAL_DETECTOR" onclick="toggleCategoryFilter('METAL DETECTOR')">Metal Detector</button>
                <button class="filter-btn" id="btn_X-RAY" onclick="toggleCategoryFilter('X-RAY')">X-Ray</button>
                <button class="filter-btn" id="btn_CHECKWEIGHER" onclick="toggleCategoryFilter('CHECKWEIGHER')">Checkweigher</button>
                <button class="filter-btn" id="btn_INSPECTION" onclick="toggleCategoryFilter('INSPECTION')">Inspection</button>
                <button class="filter-btn" id="btn_PROCESSING" onclick="toggleCategoryFilter('PROCESSING')">Processing</button>
                <button class="filter-btn" id="btn_OTHER" onclick="toggleCategoryFilter('OTHER')">Other</button>
            </div>
        </div>
    </div>

    <main class="grid" id="catalogGrid"></main>
    <div id="noResults">No records match your active search sequence.</div>

    <div class="modal-overlay" id="detailModal" onclick="closeDetails(event)">
        <div class="modal-box" onclick="event.stopPropagation()">
            <button class="close-modal" onclick="document.getElementById('detailModal').style.display='none';">&times;</button>
            <div class="modal-title" id="m-name">Repeated Partner Name</div>
            
            <div class="modal-section">
                <div class="section-label">Core System Classifications</div>
                <div class="modal-pills" id="m-products"></div>
            </div>
            
            <div class="modal-section">
                <div class="section-label">Distribution Footprint / Regional Access</div>
                <div class="section-value" id="m-distribution">N/A</div>
            </div>
            
            <div class="modal-section">
                <div class="section-label">Direct Contact Route</div>
                <div class="section-value" id="m-contacts">N/A</div>
            </div>
            
            <div class="modal-section">
                <div class="section-label">Technical Profile Summary</div>
                <div class="section-value" id="m-about" style="white-space: pre-line;">Clean parsed paragraph content block.</div>
            </div>
        </div>
    </div>

    <div class="lightbox-overlay" id="imageLightbox" onclick="this.style.display='none';">
        <img class="lightbox-img" id="lightboxTargetSrc" src="" alt="Expanded View">
    </div>

    <script>
        const dataset = __DATA__;
        let activeCategoryFilter = null;

        function renderGrid(data) {
            const grid = document.getElementById('catalogGrid');
            const noResults = document.getElementById('noResults');
            grid.innerHTML = '';
            
            if (data.length === 0) {
                noResults.style.display = 'block';
                return;
            }
            noResults.style.display = 'none';

            data.forEach(item => {
                const card = document.createElement('div');
                card.className = 'card';

                let imgHtml = '';
                if (item.images.length > 0) {
                    item.images.forEach(img => {
                        imgHtml += `<img class="gallery-img" src="${img}" onerror="this.style.display='none';" onclick="openLightbox('${img}', event)" alt="Hardware">`;
                    });
                } else {
                    imgHtml = '<div class="no-images">No Visual Records Linked</div>';
                }

                let cardTagsHtml = '';
                if (item.keywords && item.keywords !== 'N/A') {
                    item.keywords.split(',').forEach(t => {
                        cardTagsHtml += `<span class="tag">${t.trim()}</span>`;
                    });
                } else {
                    cardTagsHtml = '<span class="tag" style="color:#94a3b8; border-color:#e2e8f0;">OTHER</span>';
                }

                card.innerHTML = `
                    <div class="image-gallery">${imgHtml}</div>
                    <div class="card-content">
                        <div class="company-name" title="${item.name}">${item.name}</div>
                        <div class="card-keywords-box">
                            ${cardTagsHtml}
                        </div>
                        <button class="see-details-btn" onclick="launchDetails(${JSON.stringify(item).replace(/"/g, '&quot;')})">See Details</button>
                    </div>
                `;
                grid.appendChild(card);
            });
        }

        function openLightbox(imgUrl, event) {
            event.stopPropagation();
            document.getElementById('lightboxTargetSrc').src = imgUrl;
            document.getElementById('imageLightbox').style.display = 'flex';
        }

        function launchDetails(item) {
            document.getElementById('m-name').innerText = item.name;
            document.getElementById('m-distribution').innerText = `Hub Origin: ${item.region} | Export Target Networks: ${item.distribution}`;
            document.getElementById('m-contacts').innerText = item.contacts === 'N/A' ? 'No direct electronic communication listed' : `Email Endpoint: ${item.contacts}`;
            document.getElementById('m-about').innerText = item.description;
            
            const modalPills = document.getElementById('m-products');
            modalPills.innerHTML = '';
            
            if(item.category !== 'N/A') {
                const catPill = document.createElement('span');
                catPill.className = 'kw-pill';
                catPill.innerText = item.category;
                modalPills.appendChild(catPill);
            }
            
            if (item.keywords && item.keywords !== 'N/A') {
                item.keywords.split(',').forEach(tok => {
                    const pill = document.createElement('span');
                    pill.className = 'kw-pill';
                    pill.innerText = tok.trim();
                    modalPills.appendChild(pill);
                });
            }
            
            document.getElementById('detailModal').style.display = 'flex';
        }

        function closeDetails(e) {
            if(e.target.id === 'detailModal') {
                document.getElementById('detailModal').style.display = 'none';
            }}

        function resetScrollToTop() {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        }

        function toggleCategoryFilter(category) {
            const elementId = "btn_" + category.replace(/ /g, '_');
            const targetBtn = document.getElementById(elementId);
            
            document.querySelectorAll('.filter-btn').forEach(btn => btn.classList.remove('active'));
            
            if (activeCategoryFilter === category) {
                activeCategoryFilter = null;
            } else {
                activeCategoryFilter = category;
                if(targetBtn) targetBtn.classList.add('active');
            }
            
            filterCatalog();
            resetScrollToTop();
        }

        function handleSearchInput() {
            filterCatalog();
        }

        function filterCatalog() {
            const textQuery = document.getElementById('searchBar').value.toLowerCase().trim();
            
            const filtered = dataset.filter(item => {
                const matchesText = item.name.toLowerCase().includes(textQuery) ||
                                    item.description.toLowerCase().includes(textQuery) ||
                                    item.keywords.toLowerCase().includes(textQuery) ||
                                    item.category.toLowerCase().includes(textQuery) ||
                                    item.region.toLowerCase().includes(textQuery);
                                    
                const matchesCategory = !activeCategoryFilter || item.keywords.toUpperCase().includes(activeCategoryFilter.toUpperCase());
                
                return matchesText && matchesCategory;
            });
            
            renderGrid(filtered);
            document.getElementById('counter').innerText = filtered.length + " / " + dataset.length + " Displayed";
        }

        renderGrid(dataset);
    </script>
</body>
</html>"""

# Safe variable interpolation injection
html_output_final = html_template.replace("__DATA__", json.dumps(companies)).replace("__COUNT__", str(len(companies)))

with open(HTML_OUTPUT, mode='w', encoding='utf-8') as f:
    f.write(html_output_final)

print(f"[✓] Gallery rebuilt with safe layout text rendering fields successfully!")