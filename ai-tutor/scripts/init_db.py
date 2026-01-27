#!/usr/bin/env python3
"""Initialize database with schema and sample data"""

import sys
sys.path.append('.')

from app.models.database import init_db, SessionLocal, Course, Student
from app.config import get_settings

def main():
    print("Initializing database...")
    
    # Create tables
    init_db()
    print("✓ Database schema created")
    
    # Add sample courses
    db = SessionLocal()
    
    try:
        # Check if courses already exist
        existing_courses = db.query(Course).count()
        
        if existing_courses == 0:
            sample_courses = [
                Course(
                    code="CS101",
                    name="Introduction to Computer Science",
                    department="Computer Science",
                    syllabus_version="2024.1"
                ),
                Course(
                    code="CS201",
                    name="Data Structures and Algorithms",
                    department="Computer Science",
                    syllabus_version="2024.1"
                ),
                Course(
                    code="MATH101",
                    name="Calculus I",
                    department="Mathematics",
                    syllabus_version="2024.1"
                ),
                Course(
                    code="PHYS101",
                    name="Physics I",
                    department="Physics",
                    syllabus_version="2024.1"
                ),
            ]
            
            for course in sample_courses:
                db.add(course)
            
            db.commit()
            print(f"✓ Added {len(sample_courses)} sample courses")
        else:
            print(f"✓ Database already has {existing_courses} courses")
        
        print("\nDatabase initialization complete!")
        print("\nSample courses:")
        for course in db.query(Course).all():
            print(f"  - {course.code}: {course.name}")
    
    finally:
        db.close()

if __name__ == "__main__":
    main()
