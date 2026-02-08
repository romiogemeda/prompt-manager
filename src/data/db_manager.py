import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="prompts.db"):
        self.db_name = db_name
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_name, check_same_thread=False)
        # Enable foreign key constraints (disabled by default in SQLite)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_db(self):
        """Creates tables if they don't exist."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # 1. Prompts Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prompts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT
            )
        ''')

        # 2. Tags Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')

        # 3. Prompt-Tags Link (Many-to-Many)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prompt_tags (
                prompt_id INTEGER,
                tag_id INTEGER,
                FOREIGN KEY(prompt_id) REFERENCES prompts(id) ON DELETE CASCADE,
                FOREIGN KEY(tag_id) REFERENCES tags(id) ON DELETE CASCADE,
                PRIMARY KEY (prompt_id, tag_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Seed sample prompts if database is empty
        self._seed_sample_prompts()
    
    def _seed_sample_prompts(self):
        """Adds sample prompts to the database if it's empty (for new users)."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Check if database is empty
        cursor.execute("SELECT COUNT(*) FROM prompts")
        count = cursor.fetchone()[0]
        conn.close()
        
        if count > 0:
            return  # Database already has data, skip seeding
        
        # Sample 1: Dynamic Prompt (with variables)
        self.add_prompt(
            title="Email Introduction Generator",
            content="""Subject: Introduction from {{sender_name}}

Dear {{recipient_name}},

I hope this email finds you well. My name is {{sender_name}}, and I'm reaching out to introduce myself and explore potential opportunities for {{purpose}}.

I came across {{company_name}} and was impressed by {{specific_detail}}. I believe my experience in {{expertise_area}} could be valuable to your team.

Would you be available for a brief {{meeting_duration}} call next week to discuss this further?

Best regards,
{{sender_name}}
{{sender_title}}""",
            tags=["email", "dynamic", "business", "template"]
        )
        
        # Sample 2: Static Prompt (no variables)
        self.add_prompt(
            title="Code Review Checklist",
            content="""# Code Review Checklist

## Functionality
- [ ] Does the code work as intended?
- [ ] Are edge cases handled properly?
- [ ] Are error conditions handled gracefully?

## Code Quality
- [ ] Is the code readable and well-organized?
- [ ] Are variable and function names clear and descriptive?
- [ ] Is there any duplicated code that could be refactored?
- [ ] Are comments used appropriately (not too many, not too few)?

## Performance
- [ ] Are there any obvious performance bottlenecks?
- [ ] Is the algorithm efficient for the expected data size?
- [ ] Are resources (files, connections) properly closed?

## Security
- [ ] Is user input validated and sanitized?
- [ ] Are there any potential security vulnerabilities?
- [ ] Are sensitive data properly protected?

## Testing
- [ ] Are there adequate unit tests?
- [ ] Do all tests pass?
- [ ] Is the test coverage sufficient?

## Documentation
- [ ] Is the code properly documented?
- [ ] Are complex sections explained?
- [ ] Is the README updated if needed?""",
            tags=["checklist", "static", "development", "quality"]
        )

    def add_prompt(self, title: str, content: str, tags: list[str]):
        """Creates a prompt and handles tag associations."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Insert Prompt
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("INSERT INTO prompts (title, content, created_at) VALUES (?, ?, ?)", 
                           (title, content, created_at))
            prompt_id = cursor.lastrowid
            
            # Handle Tags
            for tag_name in tags:
                tag_name = tag_name.strip().lower()
                if not tag_name: continue
                
                # Insert tag if not exists (IGNORE skips if exists)
                cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag_name,))
                
                # Get tag ID
                cursor.execute("SELECT id FROM tags WHERE name = ?", (tag_name,))
                tag_id = cursor.fetchone()[0]
                
                # Link
                cursor.execute("INSERT INTO prompt_tags (prompt_id, tag_id) VALUES (?, ?)", 
                               (prompt_id, tag_id))
            
            conn.commit()
            return prompt_id
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def get_all_prompts(self):
        """Returns list of prompts with their tags joined as a string."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT p.id, p.title, p.content, GROUP_CONCAT(t.name, ', ') as tags
            FROM prompts p
            LEFT JOIN prompt_tags pt ON p.id = pt.prompt_id
            LEFT JOIN tags t ON pt.tag_id = t.id
            GROUP BY p.id
            ORDER BY p.id DESC
        '''
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to dictionary for easier UI handling
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "title": row[1],
                "content": row[2],
                "tags": row[3] if row[3] else ""
            })
        return results

    def update_prompt(self, prompt_id: int, title: str, content: str, tags: list[str]):
        """Updates an existing prompt and its tags."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Update Prompt details
            cursor.execute("UPDATE prompts SET title = ?, content = ? WHERE id = ?", 
                           (title, content, prompt_id))
            
            # Update Tags: Strategy -> Remove all existing links and re-add new ones
            # This is simpler than calculating diffs for M:N relationships
            cursor.execute("DELETE FROM prompt_tags WHERE prompt_id = ?", (prompt_id,))
            
            for tag_name in tags:
                tag_name = tag_name.strip().lower()
                if not tag_name: continue
                
                # Insert tag if not exists
                cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag_name,))
                
                # Get tag ID
                cursor.execute("SELECT id FROM tags WHERE name = ?", (tag_name,))
                tag_id = cursor.fetchone()[0]
                
                # Link
                cursor.execute("INSERT INTO prompt_tags (prompt_id, tag_id) VALUES (?, ?)", 
                               (prompt_id, tag_id))
            
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def get_recent_prompts(self, limit: int = 10):
        """Returns the most recently created prompts."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT p.id, p.title, p.content, p.created_at, GROUP_CONCAT(t.name, ', ') as tags
            FROM prompts p
            LEFT JOIN prompt_tags pt ON p.id = pt.prompt_id
            LEFT JOIN tags t ON pt.tag_id = t.id
            GROUP BY p.id
            ORDER BY p.created_at DESC
            LIMIT ?
        '''
        cursor.execute(query, (limit,))
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "title": row[1],
                "content": row[2],
                "created_at": row[3],
                "tags": row[4] if row[4] else ""
            })
        return results

    def get_prompts_by_tag(self, tag_name: str):
        """Returns all prompts that have a specific tag."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Normalize tag name (lowercase, strip whitespace)
        tag_name = tag_name.strip().lower()
        
        query = '''
            SELECT p.id, p.title, p.content, GROUP_CONCAT(t.name, ', ') as tags
            FROM prompts p
            JOIN prompt_tags pt ON p.id = pt.prompt_id
            JOIN tags t ON pt.tag_id = t.id
            WHERE p.id IN (
                SELECT pt2.prompt_id 
                FROM prompt_tags pt2 
                JOIN tags t2 ON pt2.tag_id = t2.id 
                WHERE t2.name = ?
            )
            GROUP BY p.id
            ORDER BY p.id DESC
        '''
        cursor.execute(query, (tag_name,))
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "title": row[1],
                "content": row[2],
                "tags": row[3] if row[3] else ""
            })
        return results

    def get_all_tags(self):
        """Returns all unique tags from the database with their prompt counts."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT t.name, COUNT(pt.prompt_id) as count
            FROM tags t
            LEFT JOIN prompt_tags pt ON t.id = pt.tag_id
            GROUP BY t.id
            HAVING count > 0
            ORDER BY count DESC
        '''
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [{"name": row[0], "count": row[1]} for row in rows]

    def delete_prompt(self, prompt_id: int):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM prompts WHERE id = ?", (prompt_id,))
        conn.commit()
        conn.close()

    def cleanup_orphaned_data(self):
        """Remove orphaned tags and associations that have no prompts."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Remove orphaned prompt_tags entries (where prompt no longer exists)
            cursor.execute("""
                DELETE FROM prompt_tags 
                WHERE prompt_id NOT IN (SELECT id FROM prompts)
            """)
            
            # Remove tags that have no associations
            cursor.execute("""
                DELETE FROM tags 
                WHERE id NOT IN (SELECT DISTINCT tag_id FROM prompt_tags)
            """)
            
            conn.commit()
            deleted_count = cursor.rowcount
            return deleted_count
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

# --- Test Block ---
if __name__ == "__main__":
    # Remove old db for clean test
    if os.path.exists("test_prompts.db"): os.remove("test_prompts.db")
    
    db = DatabaseManager("test_prompts.db")
    pid = db.add_prompt("My Test Prompt", "Hello {{name}}", ["#test", "#demo"])
    print(f"Added Prompt ID: {pid}")
    
    all_data = db.get_all_prompts()
    print("Database Content:", all_data)