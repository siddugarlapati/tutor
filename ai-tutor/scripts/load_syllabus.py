#!/usr/bin/env python3
"""Load syllabus content into vector database"""

import sys
sys.path.append('.')

import argparse
from pathlib import Path
from pypdf import PdfReader
from docx import Document

from app.services.rag_service import rag_service
from app.models.database import SessionLocal, Course, KnowledgeSource
import hashlib
from datetime import datetime

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file_path: str) -> str:
    """Extract text from DOCX file"""
    doc = Document(file_path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text

def extract_text_from_txt(file_path: str) -> str:
    """Extract text from TXT file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> list:
    """Split text into overlapping chunks"""
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        if len(chunk) > 100:
            chunks.append(chunk)
    
    return chunks

def main():
    parser = argparse.ArgumentParser(description='Load syllabus into vector database')
    parser.add_argument('--course', required=True, help='Course code (e.g., CS101)')
    parser.add_argument('--file', required=True, help='Path to syllabus file (PDF, DOCX, or TXT)')
    parser.add_argument('--topic', default='General', help='Topic name')
    
    args = parser.parse_args()
    
    # Check if file exists
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File not found: {args.file}")
        sys.exit(1)
    
    # Check if course exists
    db = SessionLocal()
    course = db.query(Course).filter(Course.code == args.course).first()
    
    if not course:
        print(f"Error: Course {args.course} not found")
        print("Available courses:")
        for c in db.query(Course).all():
            print(f"  - {c.code}: {c.name}")
        db.close()
        sys.exit(1)
    
    print(f"Loading syllabus for {course.code}: {course.name}")
    print(f"File: {args.file}")
    
    # Extract text based on file type
    file_ext = file_path.suffix.lower()
    
    try:
        if file_ext == '.pdf':
            text = extract_text_from_pdf(args.file)
        elif file_ext == '.docx':
            text = extract_text_from_docx(args.file)
        elif file_ext == '.txt':
            text = extract_text_from_txt(args.file)
        else:
            print(f"Error: Unsupported file type: {file_ext}")
            print("Supported types: .pdf, .docx, .txt")
            sys.exit(1)
        
        print(f"✓ Extracted {len(text)} characters")
        
        # Chunk text
        chunks = chunk_text(text, chunk_size=512, overlap=50)
        print(f"✓ Created {len(chunks)} chunks")
        
        # Add to vector database
        content_hash = hashlib.sha256(text.encode()).hexdigest()
        
        # Check if already loaded
        existing = db.query(KnowledgeSource).filter(
            KnowledgeSource.content_hash == content_hash
        ).first()
        
        if existing:
            print("⚠ This content is already loaded (same hash)")
            response = input("Continue anyway? (y/n): ")
            if response.lower() != 'y':
                print("Aborted")
                sys.exit(0)
        
        for i, chunk in enumerate(chunks):
            rag_service.add_syllabus_content(
                text=chunk,
                course_code=args.course,
                topic=args.topic,
                metadata={
                    'source_file': file_path.name,
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                }
            )
        
        print(f"✓ Indexed {len(chunks)} chunks in vector database")
        
        # Store in knowledge sources
        source = KnowledgeSource(
            source_type='syllabus',
            url=f"file://{file_path.absolute()}",
            title=f"{course.code} - {args.topic}",
            content_hash=content_hash,
            crawled_at=datetime.utcnow(),
            last_verified=datetime.utcnow(),
            is_active=True,
            metadata={
                'course': args.course,
                'topic': args.topic,
                'file_name': file_path.name,
                'chunks': len(chunks)
            }
        )
        db.add(source)
        db.commit()
        
        print("✓ Saved to knowledge sources database")
        print("\nSyllabus loaded successfully!")
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        db.close()

if __name__ == "__main__":
    main()
