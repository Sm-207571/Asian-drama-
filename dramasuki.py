import requests
from bs4 import BeautifulSoup

BASE_URL = "https://dramasuki.xyz"
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

def get_streams(media_type, media_id, config):
    """
    الدالة الرئيسية التي يطلبها التطبيق مباشرة
    """
    streams = []
    try:
        # البحث عن العنوان أو معرف المادة
        search_url = f"{BASE_URL}/?s={media_id}"
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # جلب أول رابط نتيجة يطابق البحث
        target_page = None
        for a_tag in soup.find_all('a', href=True):
            if media_id.lower() in a_tag.text.lower() and a_tag['href'].startswith(BASE_URL):
                target_page = a_tag['href']
                break
                
        # إذا وجد الصفحة، يدخل يستخرج روابط الفيديو المباشرة
        if target_page:
            page_resp = requests.get(target_page, headers=HEADERS, timeout=10)
            page_soup = BeautifulSoup(page_resp.text, 'html.parser')
            
            for a_tag in page_soup.find_all('a', href=True):
                file_url = a_tag['href']
                if any(file_url.lower().endswith(ext) for ext in ['.mp4', '.mkv', '.avi', '.mov']):
                    streams.append({
                        'name': 'Dramasuki RAW',
                        'title': a_tag.text.strip() or 'Direct Stream',
                        'url': file_url
                    })
    except Exception as e:
        print(f"Error fetching streams: {e}")
        
    return streams
