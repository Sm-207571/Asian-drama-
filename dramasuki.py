import requests
from bs4 import BeautifulSoup

class DramaSukiScraper:
    def __init__(self):
        self.base_url = "https://dramasuki.xyz"
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

    def search(self, query):
        try:
            search_url = f"{self.base_url}/?s={query}"
            response = requests.get(search_url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            for a_tag in soup.find_all('a', href=True):
                title = a_tag.text.strip()
                link = a_tag['href']
                if title and query.lower() in title.lower() and link.startswith(self.base_url):
                    results.append({'title': title, 'url': link})
            return results
        except Exception:
            return []

    def get_streams(self, page_url):
        try:
            response = requests.get(page_url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            streams = []
            for a_tag in soup.find_all('a', href=True):
                file_url = a_tag['href']
                if any(file_url.lower().endswith(ext) for ext in ['.mp4', '.mkv', '.avi', '.mov']):
                    quality_label = a_tag.text.strip() or "Direct Stream"
                    streams.append({
                        'quality': quality_label,
                        'url': file_url,
                        'headers': {'Referer': self.base_url}
                    })
            return streams
        except Exception:
            return []
