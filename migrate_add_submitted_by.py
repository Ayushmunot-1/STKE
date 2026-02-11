#!/usr/bin/env python3
"""
Database migration script to add submitted_by column to messages, tasks, and decisions tables.
This enables user-scoped data so each user sees only their own tasks/decisions.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.database import engine


def add_submitted_by_columns():
    """Add submitted_by foreign key columns to messages, tasks, and decisions"""

    with engine.connect() as connection:
        trans = connection.begin()

        try:
            # --- MESSAGES TABLE ---
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'messages' AND column_name = 'submitted_by'
            """))
            if not result.fetchone():
                connection.execute(text("""
                    ALTER TABLE messages 
                    ADD COLUMN submitted_by INTEGER REFERENCES users(id)
                """))
                print("✅ Added submitted_by to messages table")
            else:
                print("✓ messages.submitted_by already exists")

            # --- TASKS TABLE ---
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'tasks' AND column_name = 'submitted_by'
            """))
            if not result.fetchone():
                connection.execute(text("""
                    ALTER TABLE tasks 
                    ADD COLUMN submitted_by INTEGER REFERENCES users(id)
                """))
                print("✅ Added submitted_by to tasks table")
            else:
                print("✓ tasks.submitted_by already exists")

            # --- DECISIONS TABLE ---
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'decisions' AND column_name = 'submitted_by'
            """))
            if not result.fetchone():
                connection.execute(text("""
                    ALTER TABLE decisions 
                    ADD COLUMN submitted_by INTEGER REFERENCES users(id)
                """))
                print("✅ Added submitted_by to decisions table")
            else:
                print("✓ decisions.submitted_by already exists")

            trans.commit()
            print("\n🎉 Migration completed successfully!")
            print("ℹ️  Old data without submitted_by will not appear for any user.")
            print("   New extractions will be properly scoped per user.")

        except Exception as e:
            trans.rollback()
            print(f"❌ Migration failed: {e}")
            raise


if __name__ == "__main__":
    add_submitted_by_columns()
