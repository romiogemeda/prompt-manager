"""
Test script to verify orphaned tags are cleaned up properly
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.data.db_manager import DatabaseManager

def test_orphaned_tags_cleanup():
    db = DatabaseManager()
    
    print("=== Before Cleanup ===")
    print(f"All prompts: {len(db.get_all_prompts())}")
    print(f"All tags: {db.get_all_tags()}")
    
    # Run cleanup
    print("\n=== Running Cleanup ===")
    deleted = db.cleanup_orphaned_data()
    print(f"Deleted {deleted} orphaned records")
    
    print("\n=== After Cleanup ===")
    print(f"All prompts: {len(db.get_all_prompts())}")
    print(f"All tags: {db.get_all_tags()}")
    
if __name__ == "__main__":
    test_orphaned_tags_cleanup()
