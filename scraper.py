import os
import time
import random
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait as wait
from selenium.webdriver.support import expected_conditions as EC

# ======================================================
# CONFIGURATION
# ======================================================
DOWNLOAD_PATH = '/Users/DATA/Wipo crawler demo/Jfrequest/files'
DOC_FILE = "final_miss.xlsx"   # Excel containing "DocId" or "DownloadLink"
PROGRESS_FILE = "/Users/DATA/Wipo crawler demo/Jfrequest/progress.txt"     # File to save current progress

# ======================================================
# CHROME SETTINGS
# ======================================================
def customChromeOptions():
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_experimental_option("prefs", {
        "download.default_directory": DOWNLOAD_PATH,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    })
    chrome_options.add_argument("--start-maximized")
    return chrome_options

# ======================================================
# FUNCTION TO DOWNLOAD FILES
# ======================================================
def download_patent_documents(driver, url, doc_id):
    """Open the WIPO detail page and download XML/ZIP file."""
    try:
        driver.get(url)
        time.sleep(random.uniform(2, 4))

        # Wait for 'Documents' tab and click
        docs_tab = wait(driver, 5).until(
            EC.element_to_be_clickable((By.LINK_TEXT, "Documents"))
        )
        docs_tab.click()
        time.sleep(2)

        # Find all download links
        links = driver.find_elements(By.TAG_NAME, "a")
        link_texts = [ele.text for ele in links]

        if "XML" in link_texts:
            xml_links = driver.find_elements(By.LINK_TEXT, "XML")
            target = xml_links[1] if len(xml_links) > 1 else xml_links[0]
            target.click()
            print(f":arrow_down: Downloaded XML for {doc_id}")

        elif "ZIP(XML + TIFFs)" in link_texts:
            zip_link = driver.find_elements(By.LINK_TEXT, "ZIP(XML + TIFFs)")[0]
            zip_link.click()
            print(f":arrow_down: Downloaded ZIP for {doc_id}")

        else:
            print(f":warning: No downloadable document found for {doc_id}")
            return False

        # Wait randomly before next download
        time.sleep(random.uniform(2, 10))
        return True

    except Exception as e:
        print(f":x: Error downloading {doc_id}: {e}")
        return False


# ======================================================
# MAIN EXECUTION
# ======================================================
# Load document data
data = pd.read_excel(DOC_FILE)
data = data.iloc[500:]
if "DownloadLink" not in data.columns or "DocId" not in data.columns:
    raise ValueError(":x: The Excel file must contain columns: 'DocId' and 'DownloadLink'")

# Flatten all doc IDs and links
all_links = list(zip(data["DocId"].tolist(), data["DownloadLink"].tolist()))

# Load last progress
if os.path.exists(PROGRESS_FILE):
    with open(PROGRESS_FILE, "r") as f:
        start_index = int(f.read().strip() or 0)
else:
    start_index = 0

print(f":receipt: Total patents: {len(all_links)}")
print(f":arrow_forward: Starting from index: {start_index}")

driver = webdriver.Chrome(options=customChromeOptions())
success, fail = 0, 0

for i, (doc_id, link) in enumerate(all_links[start_index:], start=start_index):
    print(f"\n({i+1}/{len(all_links)}) Processing docId: {doc_id}")

    ok = download_patent_documents(driver, link, doc_id)
    if ok:
        success += 1
        # Save progress after each success
        with open(PROGRESS_FILE, "w") as f:
            f.write(str(i + 1))
    else:
        fail += 1

driver.quit()

print(f"\n:white_check_mark: Completed downloads — Success: {success}, Failed: {fail}")
print(f":open_file_folder: Files saved in: {DOWNLOAD_PATH}")
print(f":floppy_disk: Progress saved to: {PROGRESS_FILE}")