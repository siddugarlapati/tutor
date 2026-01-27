from workers.celery_app import celery_app
from datetime import datetime, timedelta
from typing import Dict

from app.services.rag_service import rag_service
from app.models.database import SessionLocal, KnowledgeSource

@celery_app.task(name='workers.indexer.update_freshness_scores')
def update_freshness_scores() -> Dict:
    """Update freshness scores for web content based on age"""
    
    db = SessionLocal()
    updated_count = 0
    
    try:
        # Get all web sources
        sources = db.query(KnowledgeSource).filter(
            KnowledgeSource.source_type == 'web',
            KnowledgeSource.is_active == True
        ).all()
        
        now = datetime.utcnow()
        
        for source in sources:
            if not source.crawled_at:
                continue
            
            days_old = (now - source.crawled_at).days
            
            # Calculate freshness score
            if days_old < 7:
                freshness = 1.0
            elif days_old < 30:
                freshness = 0.8
            elif days_old < 90:
                freshness = 0.5
            elif days_old < 180:
                freshness = 0.3
            else:
                freshness = 0.1
                # Mark very old content as inactive
                if days_old > 365:
                    source.is_active = False
            
            # Update metadata
            if source.metadata:
                source.metadata['freshness_score'] = freshness
            else:
                source.metadata = {'freshness_score': freshness}
            
            updated_count += 1
        
        db.commit()
        
        return {
            'status': 'completed',
            'sources_updated': updated_count,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    finally:
        db.close()

@celery_app.task(name='workers.indexer.cleanup_old_content')
def cleanup_old_content(days_threshold: int = 365) -> Dict:
    """Remove very old content from vector DB"""
    
    db = SessionLocal()
    removed_count = 0
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days_threshold)
        
        # Find old sources
        old_sources = db.query(KnowledgeSource).filter(
            KnowledgeSource.source_type == 'web',
            KnowledgeSource.crawled_at < cutoff_date,
            KnowledgeSource.is_active == True
        ).all()
        
        for source in old_sources:
            # Mark as inactive
            source.is_active = False
            removed_count += 1
        
        db.commit()
        
        return {
            'status': 'completed',
            'sources_archived': removed_count,
            'cutoff_date': cutoff_date.isoformat()
        }
    
    finally:
        db.close()
