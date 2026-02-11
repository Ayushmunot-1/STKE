#!/usr/bin/env python3
"""
Database migration script to add normalized_title and owner_name columns to tasks table
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.database import engine, get_db
from app.nlp_engine import normalize_task_title
from app import models

def migrate_database():
    """Add new columns and populate normalized_title for existing tasks"""
    
    with engine.connect() as connection:
        # Start transaction
        trans = connection.begin()
        
        try:
            # Check if normalized_title column exists
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'tasks' AND column_name = 'normalized_title'
            """))
            
            if not result.fetchone():
                print("Adding normalized_title column...")
                connection.execute(text("""
                    ALTER TABLE tasks 
                    ADD COLUMN normalized_title VARCHAR(255) DEFAULT ''
                """))
                
                # Create index
                connection.execute(text("""
                    CREATE INDEX idx_tasks_normalized_title ON tasks(normalized_title)
                """))
                print("✓ Added normalized_title column with index")
            else:
                print("✓ normalized_title column already exists")
            
            # Check if owner_name column exists
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'tasks' AND column_name = 'owner_name'
            """))
            
            if not result.fetchone():
                print("Adding owner_name column...")
                connection.execute(text("""
                    ALTER TABLE tasks 
                    ADD COLUMN owner_name VARCHAR(100)
                """))
                print("✓ Added owner_name column")
            else:
                print("✓ owner_name column already exists")
            
            # Commit schema changes
            trans.commit()
            print("✓ Schema migration completed")
            
        except Exception as e:
            trans.rollback()
            print(f"✗ Schema migration failed: {e}")
            return False
    
    # Now populate normalized_title for existing tasks
    try:
        db = next(get_db())
        tasks = db.query(models.Task).all()
        
        updated_count = 0
        for task in tasks:
            if not task.normalized_title and task.title:
                task.normalized_title = normalize_task_title(task.title)
                updated_count += 1
        
        if updated_count > 0:
            db.commit()
            print(f"✓ Updated normalized_title for {updated_count} existing tasks")
        else:
            print("✓ All tasks already have normalized_title")
            
        db.close()
        return True
        
    except Exception as e:
        print(f"✗ Data migration failed: {e}")
        return False

if __name__ == "__main__":
    print("Starting database migration...")
    success = migrate_database()
    
    if success:
        print("✅ Database migration completed successfully!")
    else:
        print("❌ Database migration failed!")
        sys.exit(1)