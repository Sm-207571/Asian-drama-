import requests
from bs4 import BeautifulSoup
import re

BASE_URL = "https://dramasuki.xyz"
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}

def get_streams(media_type, media_id, config):
    streams = []
    try:
        query = str(media_id).replace('-', ' ').strip()
        search_url = f"{BASE_URL}/?s={query}"
        
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return streams
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        target_links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            text = a.text.strip().lower()
            if href.startswith(BASE_URL) and any(word in text for word in query.lower().split()):
                if href not in target_links and href != BASE_URL:
                    target_links.append(href)
        
        for link in target_links[:3]:
            try:
                page_resp = requests.get(link, headers=HEADERS, timeout=8)
                page_soup = BeautifulSoup(page_resp.text, 'html.parser')
                
                # البحث عن المشغلات والسيرفرات
                iframes = page_soup.find_all('iframe', src=True)
                for idx, iframe in enumerate(iframes, start=1):
                    src = iframe['src']
                    if src.startswith('//'):
                        src = 'https:' + src
                    streams.append({
                        'name': 'Dramasuki Stream',
                        'title': f'Server {idx}',
                        'url': src
                    })
                
                # البحث عن الروابط المباشرة
                for a_tag in page_soup.find_all('a', href=True):
                    file_url = a_tag['href']
                    if any(file_url.lower().endswith(ext) for ext in ['.mp4', '.mkv', '.avi']):
                        streams.append({
                            'name': 'Dramasuki RAW Direct',
                            'title': a_tag.text.strip() or 'Direct Link',
                            'url': file_url
                        })
            except Exception:
                continue
                
    except Exception:
        pass
        
    return streams
