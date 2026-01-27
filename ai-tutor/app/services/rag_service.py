from typing import List, Dict, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer
import hashlib
from datetime import datetime, timedelta
from app.config import get_settings

settings = get_settings()

class RAGService:
    def __init__(self):
        self.client = QdrantClient(url=settings.QDRANT_URL)
        self.embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        self.syllabus_collection = settings.QDRANT_COLLECTION_SYLLABUS
        self.web_collection = settings.QDRANT_COLLECTION_WEB
        self._ensure_collections()
    
    def _ensure_collections(self):
        """Create collections if they don't exist"""
        collections = [c.name for c in self.client.get_collections().collections]
        
        if self.syllabus_collection not in collections:
            self.client.create_collection(
                collection_name=self.syllabus_collection,
                vectors_config=VectorParams(
                    size=settings.VECTOR_DIM,
                    distance=Distance.COSINE
                )
            )
        
        if self.web_collection not in collections:
            self.client.create_collection(
                collection_name=self.web_collection,
                vectors_config=VectorParams(
                    size=settings.VECTOR_DIM,
                    distance=Distance.COSINE
                )
            )
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for text"""
        return self.embedding_model.encode(text).tolist()
    
    def add_syllabus_content(
        self,
        text: str,
        course_code: str,
        topic: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """Add syllabus content to vector DB"""
        vector = self.embed_text(text)
        content_hash = hashlib.sha256(text.encode()).hexdigest()
        
        payload = {
            "text": text,
            "course": course_code,
            "topic": topic,
            "type": "syllabus",
            "content_hash": content_hash,
            **(metadata or {})
        }
        
        point = PointStruct(
            id=content_hash[:16],  # Use first 16 chars as ID
            vector=vector,
            payload=payload
        )
        
        self.client.upsert(
            collection_name=self.syllabus_collection,
            points=[point]
        )
        
        return content_hash
    
    def add_web_content(
        self,
        text: str,
        url: str,
        title: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """Add web content to vector DB"""
        vector = self.embed_text(text)
        content_hash = hashlib.sha256(text.encode()).hexdigest()
        
        # Calculate freshness score
        crawled_at = datetime.utcnow()
        freshness_score = 1.0  # New content is fresh
        
        payload = {
            "text": text,
            "url": url,
            "title": title,
            "type": "web",
            "content_hash": content_hash,
            "crawled_at": crawled_at.isoformat(),
            "freshness_score": freshness_score,
            **(metadata or {})
        }
        
        point = PointStruct(
            id=content_hash[:16],
            vector=vector,
            payload=payload
        )
        
        self.client.upsert(
            collection_name=self.web_collection,
            points=[point]
        )
        
        return content_hash
    
    def retrieve_context(
        self,
        query: str,
        course_code: Optional[str] = None,
        current_topic: Optional[str] = None
    ) -> List[Dict]:
        """Retrieve relevant context using hybrid search"""
        query_vector = self.embed_text(query)
        results = []
        
        # Search syllabus (60% of results)
        syllabus_filter = None
        if course_code:
            syllabus_filter = Filter(
                must=[FieldCondition(key="course", match=MatchValue(value=course_code))]
            )
        
        syllabus_results = self.client.search(
            collection_name=self.syllabus_collection,
            query_vector=query_vector,
            query_filter=syllabus_filter,
            limit=settings.RAG_TOP_K_SYLLABUS
        )
        
        for hit in syllabus_results:
            results.append({
                "text": hit.payload["text"],
                "source_type": "syllabus",
                "course": hit.payload.get("course"),
                "topic": hit.payload.get("topic"),
                "score": hit.score,
                "metadata": {k: v for k, v in hit.payload.items() if k not in ["text", "course", "topic"]}
            })
        
        # Search web content (40% of results)
        # Filter for fresh content (last 90 days)
        web_filter = Filter(
            must=[
                FieldCondition(
                    key="freshness_score",
                    range={"gte": 0.5}
                )
            ]
        )
        
        web_results = self.client.search(
            collection_name=self.web_collection,
            query_vector=query_vector,
            query_filter=web_filter,
            limit=settings.RAG_TOP_K_WEB
        )
        
        for hit in web_results:
            results.append({
                "text": hit.payload["text"],
                "source_type": "web",
                "url": hit.payload.get("url"),
                "title": hit.payload.get("title"),
                "score": hit.score,
                "crawled_at": hit.payload.get("crawled_at"),
                "metadata": {k: v for k, v in hit.payload.items() if k not in ["text", "url", "title"]}
            })
        
        # Sort by score (relevance)
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return results[:5]  # Top 5 overall
    
    def format_context_for_prompt(self, results: List[Dict]) -> tuple[str, List[Dict]]:
        """Format retrieved context for LLM prompt"""
        context_parts = []
        sources = []
        
        for idx, result in enumerate(results, 1):
            source_num = f"[{idx}]"
            
            if result["source_type"] == "syllabus":
                context_parts.append(
                    f"{source_num} (Syllabus - {result.get('topic', 'General')})\n{result['text']}\n"
                )
                sources.append({
                    "number": idx,
                    "type": "syllabus",
                    "topic": result.get("topic"),
                    "course": result.get("course")
                })
            else:
                context_parts.append(
                    f"{source_num} (Web - {result.get('title', 'Unknown')})\n{result['text']}\n"
                )
                sources.append({
                    "number": idx,
                    "type": "web",
                    "title": result.get("title"),
                    "url": result.get("url"),
                    "crawled_at": result.get("crawled_at")
                })
        
        context_text = "\n".join(context_parts)
        return context_text, sources
    
    def update_freshness_scores(self):
        """Update freshness scores for web content (run daily)"""
        # This would be called by a Celery task
        # Scroll through all web content and update scores based on age
        pass

# Singleton instance
rag_service = RAGService()
