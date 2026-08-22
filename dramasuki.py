import requests
from bs4 import BeautifulSoup
import re

BASE_URL = "https://dramasuki.xyz"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5'
}

def resolve_media_id(media_id):
    """
    تحويل IMDb ID إلى اسم المسلسل النصي بالإنجليزية إذا لزم الأمر
    """
    query = str(media_id).strip()
    if query.startswith('tt') and query[2:].isdigit():
        try:
            tmdb_req = requests.get(f"https://api.themoviedb.org/3/find/{query}?api_key=15d2ea6d0da1d514f4320a7707e30d7a&external_source=imdb_id", timeout=5)
            if tmdb_req.status_code == 200:
                data = tmdb_req.json()
                results = data.get('tv_results') or data.get('movie_results')
                if results:
                    return results[0].get('name') or results[0].get('title') or query
        except Exception:
            pass
    return query

def get_streams(media_type, media_id, config):
    streams = []
    try:
        search_query = resolve_media_id(media_id)
        search_url = f"{BASE_URL}/?s={requests.utils.quote(search_query)}"
        
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return streams
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        target_pages = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            title_text = a_tag.text.strip().lower()
            if href.startswith(BASE_URL) and href != BASE_URL:
                if any(word in title_text for word in search_query.lower().split()):
                    if href not in target_pages:
                        target_pages.append(href)
                        
        if not target_pages:
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                if href.startswith(BASE_URL) and href != BASE_URL and '/page/' not in href:
                    target_pages.append(href)
                    break

        for page_url in target_pages[:2]:
            try:
                page_resp = requests.get(page_url, headers=HEADERS, timeout=8)
                if page_resp.status_code != 200:
                    continue
                    
                page_soup = BeautifulSoup(page_resp.text, 'html.parser')
                
                # 1. استخراج مشغلات الـ Embed / Iframe
                iframes = page_soup.find_all('iframe', src=True)
                for idx, iframe in enumerate(iframes, start=1):
                    src = iframe['src']
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        src = BASE_URL + src
                        
                    streams.append({
                        'name': 'Dramasuki Stream',
                        'title': f'Server Embed #{idx}',
                        'url': src,
                        'headers': {'Referer': BASE_URL}
                    })

                # 2. استخراج الروابط المباشرة الخام (RAW Direct Files)
                for a_tag in page_soup.find_all('a', href=True):
                    file_url = a_tag['href']
                    clean_url = file_url.split('?')[0].lower()
                    if any(clean_url.endswith(ext) for ext in ['.mp4', '.mkv', '.avi', '.mov']):
                        label = a_tag.text.strip() or 'Direct RAW Video'
                        streams.append({
                            'name': 'Dramasuki RAW',
                            'title': label,
                            'url': file_url,
                            'headers': {'Referer': BASE_URL}
                        })
            except Exception:
                continue

    except Exception:
        pass

    return streams
