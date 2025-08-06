import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

BASE = "https://www.ncscolorguide.com"
HEADERS = {'User-Agent': 'Mozilla/5.0'}

def get_all_color_urls():
    urls = []
    resp = requests.get(BASE, headers=HEADERS)
    soup = BeautifulSoup(resp.content, 'html.parser')
    for a in soup.select("a[href^='/ncs/']"):
        href = a['href']
        if href.count('-') >= 1:  # heuristic to filter color links
            full_url = BASE + href
            urls.append(full_url)
    return sorted(set(urls))

def parse_color_page(url):
    resp = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(resp.content, 'html.parser')
    # NCS name
    title_tag = soup.find("h1")
    ncs_name = title_tag.get_text(strip=True) if title_tag else url.split('/')[-1]
    
    # Extract RGB using regex
    text = soup.get_text(separator="\n")
    match = re.search(r"RGB code\s*R\s*(\d+)\s*G\s*(\d+)\s*B\s*(\d+)", text)
    if match:
        r, g, b = match.groups()
        return (ncs_name, f"{r},{g},{b}")
    else:
        return (ncs_name, None)

def scrape_all_colors():
    color_urls = get_all_color_urls()
    results = []
    for i, url in enumerate(color_urls, 1):
        print(f"[{i}/{len(color_urls)}] Scraping: {url}")
        ncs, rgb = parse_color_page(url)
        results.append((ncs, rgb))
        time.sleep(0.5)  # polite delay
    return results

if __name__ == "__main__":
    data = scrape_all_colors()
    df = pd.DataFrame(data, columns=["NCS Colour", "RGB Value"])
    df.to_excel("NCS_colours_with_RGB.xlsx", index=False)
    print("✅ All colors scraped and saved to 'NCS_colours_with_RGB.xlsx'")