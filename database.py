import aiosqlite
import os



DB_NAME = "job_hunter.db"

def init_db():
    import sqlite3
    with sqlite3.connect(DB_NAME) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS job_descriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                company TEXT,
                description TEXT,
                posted_date TEXT,
                source_url TEXT
            )
        """)
        
        db.execute("""
            CREATE TABLE IF NOT EXISTS extracted_skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jd_id INTEGER NOT NULL,
                skill_name TEXT NOT NULL,
                category TEXT,
                priority_level TEXT,
                FOREIGN KEY (jd_id) REFERENCES job_descriptions (id)
            )
        """)
        
        db.execute("""
            CREATE TABLE IF NOT EXISTS learning_resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                skill_id INTEGER NOT NULL,
                resource_type TEXT,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                FOREIGN KEY (skill_id) REFERENCES extracted_skills (id)
            )
        """)
        
        db.execute("""
            CREATE TABLE IF NOT EXISTS project_ideas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                skill_ids TEXT, -- Stored as JSON array string
                difficulty TEXT,
                description TEXT
            )
        """)
        
        db.commit()
        # print(f"Database {DB_NAME} initialized successfully.")

# --- Job Descriptions CRUD ---
async def add_job(title: str, company: str, description: str, posted_date: str, source_url: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "INSERT INTO job_descriptions (title, company, description, posted_date, source_url) VALUES (?, ?, ?, ?, ?)",
            (title, company, description, posted_date, source_url)
        )
        await db.commit()
        return cursor.lastrowid

async def get_jobs(limit: int = 10, offset: int = 0):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM job_descriptions LIMIT ? OFFSET ?", (limit, offset))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def get_job_by_id(job_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM job_descriptions WHERE id = ?", (job_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None

async def update_job(job_id: int, title: str = None, company: str = None, description: str = None, posted_date: str = None, source_url: str = None):
    # This is a basic update that requires checking what fields are provided
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        # Construct the query dynamically
        fields = []
        values = []
        if title: fields.append("title = ?"); values.append(title)
        if company: fields.append("company = ?"); values.append(company)
        if description: fields.append("description = ?"); values.append(description)
        if posted_date: fields.append("posted_date = ?"); values.append(posted_date)
        if source_url: fields.append("source_url = ?"); values.append(source_url)
        
        if not fields:
            return None # Nothing to update
            
        values.append(job_id)
        query = f"UPDATE job_descriptions SET {', '.join(fields)} WHERE id = ?"
        await db.execute(query, tuple(values))
        await db.commit()
        
        # Return the updated record
        cursor = await db.execute("SELECT * FROM job_descriptions WHERE id = ?", (job_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None

async def delete_job(job_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM job_descriptions WHERE id = ?", (job_id,))
        await db.commit()
        return True

# --- Extracted Skills CRUD ---
async def add_skill(jd_id: int, skill_name: str, category: str, priority_level: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "INSERT INTO extracted_skills (jd_id, skill_name, category, priority_level) VALUES (?, ?, ?, ?)",
            (jd_id, skill_name, category, priority_level)
        )
        await db.commit()
        return cursor.lastrowid

async def get_skills_by_job(jd_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM extracted_skills WHERE jd_id = ?", (jd_id,))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def update_skill(skill_id: int, skill_name: str = None, category: str = None, priority_level: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        fields, values = [], []
        if skill_name: fields.append("skill_name = ?"); values.append(skill_name)
        if category: fields.append("category = ?"); values.append(category)
        if priority_level: fields.append("priority_level = ?"); values.append(priority_level)
        
        if not fields: return None
        
        values.append(skill_id)
        query = f"UPDATE extracted_skills SET {', '.join(fields)} WHERE id = ?"
        await db.execute(query, tuple(values))
        await db.commit()
        
        cursor = await db.execute("SELECT * FROM extracted_skills WHERE id = ?", (skill_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None

async def delete_skill(skill_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM extracted_skills WHERE id = ?", (skill_id,))
        await db.commit()
        return True

# --- Learning Resources CRUD ---
async def add_resource(skill_id: int, resource_type: str, title: str, url: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "INSERT INTO learning_resources (skill_id, resource_type, title, url) VALUES (?, ?, ?, ?)",
            (skill_id, resource_type, title, url)
        )
        await db.commit()
        return cursor.lastrowid

async def get_resources_by_skill(skill_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM learning_resources WHERE skill_id = ?", (skill_id,))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def update_resource(resource_id: int, resource_type: str = None, title: str = None, url: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        fields, values = [], []
        if resource_type: fields.append("resource_type = ?"); values.append(resource_type)
        if title: fields.append("title = ?"); values.append(title)
        if url: fields.append("url = ?"); values.append(url)
        
        if not fields: return None
        
        values.append(resource_id)
        query = f"UPDATE learning_resources SET {', '.join(fields)} WHERE id = ?"
        await db.execute(query, tuple(values))
        await db.commit()
        
        cursor = await db.execute("SELECT * FROM learning_resources WHERE id = ?", (resource_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None

async def delete_resource(resource_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM learning_resources WHERE id = ?", (resource_id,))
        await db.commit()
        return True

# --- Project Ideas CRUD ---
import json

async def add_project_idea(skill_ids: list, difficulty: str, description: str):
    skill_ids_json = json.dumps(skill_ids)
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "INSERT INTO project_ideas (skill_ids, difficulty, description) VALUES (?, ?, ?)",
            (skill_ids_json, difficulty, description)
        )
        await db.commit()
        return cursor.lastrowid

async def get_project_ideas(limit: int = 10, offset: int = 0):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM project_ideas LIMIT ? OFFSET ?", (limit, offset))
        rows = await cursor.fetchall()
        # Parse JSON back to list
        results = []
        for row in rows:
            data = dict(row)
            if data['skill_ids']:
                try:
                    data['skill_ids'] = json.loads(data['skill_ids'])
                except:
                    data['skill_ids'] = []
            results.append(data)
        return results

async def update_project_idea(project_id: int, skill_ids: list = None, difficulty: str = None, description: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        fields, values = [], []
        if skill_ids is not None: 
            fields.append("skill_ids = ?") 
            values.append(json.dumps(skill_ids))
        if difficulty: fields.append("difficulty = ?"); values.append(difficulty)
        if description: fields.append("description = ?"); values.append(description)
        
        if not fields: return None
        
        values.append(project_id)
        query = f"UPDATE project_ideas SET {', '.join(fields)} WHERE id = ?"
        await db.execute(query, tuple(values))
        await db.commit()
        
        cursor = await db.execute("SELECT * FROM project_ideas WHERE id = ?", (project_id,))
        row = await cursor.fetchone()
        if row:
            data = dict(row)
            if data['skill_ids']:
                try:
                    data['skill_ids'] = json.loads(data['skill_ids'])
                except:
                    data['skill_ids'] = []
            return data
        return None

async def delete_project_idea(project_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM project_ideas WHERE id = ?", (project_id,))
        await db.commit()
        return True

# if __name__ == "__main__":
#     import asyncio
#     asyncio.run(init_db())