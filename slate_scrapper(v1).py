import undetected_chromedriver as uc
import time
import os
import requests
from bs4 import BeautifulSoup

from urllib.parse import urljoin

BASE_URL = "https://slate.uol.edu.pk"
COURSE_ID = 36869
DOWNLOAD_DIR = "./slate_files"

FILE_EXTENSIONS = ('.pdf', '.pptx', '.ppt', '.docx', '.doc', '.zip', '.rar', '.xlsx', '.xls', '.txt', '.png', '.jpg')

def is_file_link(url, text):
    url_lower = url.lower().split("?")[0]
    if any(url_lower.endswith(ext) for ext in FILE_EXTENSIONS):
        return True
    if "resource/view.php" in url:
        return True
    if "pluginfile.php" in url:
        return True
    return False

def is_folder_link(url):
    return "folder/view.php" in url or "mod/folder" in url

def is_section_link(url):
    return "mod/resource" in url or "mod/folder" in url or "mod/url" in url

def scrape_page_links(s, url, visited=None):
    if visited is None:
        visited = set()
    if url in visited:
        return []
    visited.add(url)

    print(f"  Scanning: {url[:80]}")
    try:
        r = s.get(url, allow_redirects=True, timeout=15)
        r.raise_for_status()
    except Exception as e:
        print(f"  Failed to fetch: {e}")
        return []

    soup = BeautifulSoup(r.text, "html.parser")
    found_files = []

    for a in soup.find_all("a", href=True):
        href = a["href"]
        if not href.startswith("http"):
            href = urljoin(BASE_URL, href)

        # Skip external links
        if BASE_URL not in href:
            continue

        label = a.get_text(strip=True) or href.split("/")[-1]

        if is_file_link(href, label):
            found_files.append((label, href))

        elif is_folder_link(href) and href not in visited:
            # Recurse into folder
            nested = scrape_page_links(s, href, visited)
            found_files.extend(nested)

    return found_files

def download_file(s, label, url, subfolder=""):
    target_dir = os.path.join(DOWNLOAD_DIR, subfolder) if subfolder else DOWNLOAD_DIR
    os.makedirs(target_dir, exist_ok=True)

    try:
        r = s.get(url, stream=True, allow_redirects=True, timeout=30)
        r.raise_for_status()
    except Exception as e:
        print(f"  Failed to download {label}: {e}")
        return

    cd = r.headers.get("Content-Disposition", "")
    if "filename=" in cd:
        filename = cd.split("filename=")[-1].strip().strip('"').strip("'")
    else:
        filename = url.split("/")[-1].split("?")[0] or label

    filename = "".join(c for c in filename if c not in r'\/:*?"<>|').strip()
    if not filename:
        filename = label[:50]

    # Check extension — skip if not a real file
    if not any(filename.lower().endswith(ext) for ext in FILE_EXTENSIONS):
        # Still try to save it
        pass

    filepath = os.path.join(target_dir, filename)

    # Avoid overwriting
    if os.path.exists(filepath):
        print(f"  Skipped (exists): {filename}")
        return

    with open(filepath, "wb") as f:
        for chunk in r.iter_content(8192):
            f.write(chunk)

    size_kb = os.path.getsize(filepath) // 1024
    print(f"  Downloaded: {filename} ({size_kb} KB)")

def main():
    driver = uc.Chrome()
    driver.get(f"{BASE_URL}/course/view.php?id={COURSE_ID}")

    input("\nLogin manually, wait for course page to fully load, then press Enter...")

    cookies = {c['name']: c['value'] for c in driver.get_cookies()}
    user_agent = driver.execute_script("return navigator.userAgent")
    html = driver.page_source
    driver.quit()

    s = requests.Session()
    s.cookies.update(cookies)
    s.headers.update({
        "User-Agent": user_agent,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })

    print("\nScanning course page and nested folders...")
    course_url = f"{BASE_URL}/course/view.php?id={COURSE_ID}"
    all_files = scrape_page_links(s, course_url)

    # Deduplicate by URL
    seen = set()
    unique_files = []
    for label, url in all_files:
        if url not in seen:
            seen.add(url)
            unique_files.append((label, url))

    print(f"\nFound {len(unique_files)} files total\n")

    for label, url in unique_files:
        print(f"Downloading: {label[:60]}")
        download_file(s, label, url)

    print(f"\nDone. Files saved to {os.path.abspath(DOWNLOAD_DIR)}")

if __name__ == "__main__":
    main()