from celery import Task
from workers.celery_app import celery_app
import scrapy
from scrapy.crawler import CrawlerProcess
from bs4 import BeautifulSoup
import hashlib
from datetime import datetime
from typing import List, Dict
import time

from app.config import get_settings
from app.services.rag_service import rag_service
from app.models.database import SessionLocal, KnowledgeSource

settings = get_settings()

# Whitelist of domains to crawl
CRAWL_TARGETS = {
    "documentation": [
        "https://docs.python.org/3/",
        "https://developer.mozilla.org/en-US/docs/Web",
        "https://docs.oracle.com/javase/tutorial/",
    ],
    "tech_blogs": [
        "https://martinfowler.com/",
        "https://blog.cloudflare.com/",
    ],
    "research": [
        "https://arxiv.org/list/cs.AI/recent",
    ]
}

class ContentSpider(scrapy.Spider):
    name = "content_spider"
    
    def __init__(self, start_urls, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.start_urls = start_urls
        self.crawled_content = []
    
    def parse(self, response):
        # Extract main content
        soup = BeautifulSoup(response.text, 'lxml')
        
        # Remove script, style, nav, footer
        for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
            tag.decompose()
        
        # Get text content
        text = soup.get_text(separator='\n', strip=True)
        
        # Clean up whitespace
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        clean_text = '\n'.join(lines)
        
        # Only keep if substantial content
        if len(clean_text) > 200:
            self.crawled_content.append({
                'url': response.url,
                'title': soup.title.string if soup.title else response.url,
                'content': clean_text,
                'crawled_at': datetime.utcnow()
            })
        
        # Follow links (max depth 2)
        if response.meta.get('depth', 0) < settings.CRAWLER_MAX_DEPTH:
            for link in response.css('a::attr(href)').getall():
                yield response.follow(link, self.parse)

def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
    """Split text into overlapping chunks"""
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        if len(chunk) > 100:  # Minimum chunk size
            chunks.append(chunk)
    
    return chunks

@celery_app.task(bind=True, name='workers.crawler.crawl_web_sources')
def crawl_web_sources(self: Task) -> Dict:
    """Crawl web sources and store in vector DB"""
    
    self.update_state(state='PROGRESS', meta={'status': 'Starting crawler'})
    
    all_urls = []
    for category, urls in CRAWL_TARGETS.items():
        all_urls.extend(urls)
    
    # Simple synchronous crawling (for production, use Scrapy properly)
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    
    crawled_count = 0
    indexed_count = 0
    db = SessionLocal()
    
    try:
        for url in all_urls:
            try:
                self.update_state(
                    state='PROGRESS',
                    meta={'status': f'Crawling {url}', 'crawled': crawled_count}
                )
                
                # Respect rate limit
                time.sleep(1.0 / settings.CRAWLER_RATE_LIMIT)
                
                response = session.get(
                    url,
                    headers={'User-Agent': settings.CRAWLER_USER_AGENT},
                    timeout=30
                )
                
                if response.status_code != 200:
                    continue
                
                # Parse content
                soup = BeautifulSoup(response.text, 'lxml')
                
                # Remove unwanted tags
                for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
                    tag.decompose()
                
                text = soup.get_text(separator='\n', strip=True)
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                clean_text = '\n'.join(lines)
                
                if len(clean_text) < 200:
                    continue
                
                crawled_count += 1
                
                # Calculate content hash for deduplication
                content_hash = hashlib.sha256(clean_text.encode()).hexdigest()
                
                # Check if already exists
                existing = db.query(KnowledgeSource).filter(
                    KnowledgeSource.content_hash == content_hash
                ).first()
                
                if existing:
                    # Update last_verified
                    existing.last_verified = datetime.utcnow()
                    db.commit()
                    continue
                
                # Chunk and index
                chunks = chunk_text(clean_text, settings.RAG_CHUNK_SIZE, settings.RAG_CHUNK_OVERLAP)
                
                title = soup.title.string if soup.title else url
                domain = url.split('/')[2]
                
                for chunk in chunks:
                    rag_service.add_web_content(
                        text=chunk,
                        url=url,
                        title=title,
                        metadata={'domain': domain}
                    )
                    indexed_count += 1
                
                # Store in database
                source = KnowledgeSource(
                    source_type='web',
                    url=url,
                    title=title,
                    content_hash=content_hash,
                    crawled_at=datetime.utcnow(),
                    last_verified=datetime.utcnow(),
                    is_active=True,
                    metadata={'domain': domain, 'chunks': len(chunks)}
                )
                db.add(source)
                db.commit()
                
            except Exception as e:
                print(f"Error crawling {url}: {e}")
                continue
        
        return {
            'status': 'completed',
            'urls_crawled': crawled_count,
            'chunks_indexed': indexed_count,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    finally:
        db.close()

@celery_app.task(name='workers.crawler.crawl_single_url')
def crawl_single_url(url: str) -> Dict:
    """Crawl a single URL (for manual triggers)"""
    import requests
    from bs4 import BeautifulSoup
    
    try:
        response = requests.get(
            url,
            headers={'User-Agent': settings.CRAWLER_USER_AGENT},
            timeout=30
        )
        
        soup = BeautifulSoup(response.text, 'lxml')
        
        for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
            tag.decompose()
        
        text = soup.get_text(separator='\n', strip=True)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        clean_text = '\n'.join(lines)
        
        if len(clean_text) < 200:
            return {'status': 'skipped', 'reason': 'content too short'}
        
        content_hash = hashlib.sha256(clean_text.encode()).hexdigest()
        chunks = chunk_text(clean_text, settings.RAG_CHUNK_SIZE, settings.RAG_CHUNK_OVERLAP)
        
        title = soup.title.string if soup.title else url
        domain = url.split('/')[2]
        
        for chunk in chunks:
            rag_service.add_web_content(
                text=chunk,
                url=url,
                title=title,
                metadata={'domain': domain}
            )
        
        # Store in database
        db = SessionLocal()
        try:
            source = KnowledgeSource(
                source_type='web',
                url=url,
                title=title,
                content_hash=content_hash,
                crawled_at=datetime.utcnow(),
                last_verified=datetime.utcnow(),
                is_active=True,
                metadata={'domain': domain, 'chunks': len(chunks)}
            )
            db.add(source)
            db.commit()
        finally:
            db.close()
        
        return {
            'status': 'success',
            'url': url,
            'chunks_indexed': len(chunks)
        }
    
    except Exception as e:
        return {
            'status': 'error',
            'url': url,
            'error': str(e)
        }
