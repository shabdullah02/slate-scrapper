# slate-scrapper

A Python script to automatically download study material from Slate LMS (University of Lahore).

## What it does

- Opens a real Chrome browser for you to login manually
- Bypasses Cloudflare bot protection naturally
- Scrapes the course page for downloadable files
- Recursively searches nested folders
- Downloads PDF, PPTX, DOCX, ZIP, XLSX, and more
- Skips already-downloaded files

## Requirements

- Python 3.12+
- Google Chrome installed
- Conda or virtualenv

## Installation

```bash
pip install requests beautifulsoup4 undetected-chromedriver
```

## Usage

1. Set your course ID in the script:
```python
COURSE_ID = 36869
```

2. Run the script:
```bash
python slate_scrapper.py
```

3. A Chrome window will open. Login to Slate manually, wait for the course page to fully load, then press Enter in the terminal.

4. Files will be downloaded to `./slate_files/`

## Supported file types

`.pdf` `.pptx` `.ppt` `.docx` `.doc` `.zip` `.rar` `.xlsx` `.xls` `.txt` `.png` `.jpg`

## Notes

- Keep the browser window open until you press Enter
- MoodleSession cookie is extracted automatically from the live browser session
- Files are saved with their original filenames
