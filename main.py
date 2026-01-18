from fastmcp import FastMCP
import aiosqlite
from pathlib import Path
from datetime import date
import asyncio
import os

mcp = FastMCP("job-Hunter")

# Prefer current working directory (since that's where MCP server is started)
DATA_DIR = Path(os.getcwd()) / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_NAME = os.path.join(DATA_DIR, "job_hunter.db")
os.access(str(DB_NAME.parent), os.W_OK)

async def init_db():
    import sqlite3
    async with sqlite3.connect(DB_NAME) as db:
        await db.execute("PRAGMA journal_mode=WAL")
        await db.execute("""
            CREATE TABLE IF NOT EXISTS job_descriptions (
                job_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                company TEXT,
                description TEXT,
                posted_date TEXT,
                source_url TEXT,
                access_date TEXT
            )
        """)
        await db.commit()
        
        
@mcp.tool()
async def add_job(title: str, company: str, description: str, posted_date: str, source_url: str, access_date:str):
    """
    add the job description in the databse
    """
    
    try :
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute("PRAGMA journal_mode=WAL")
            cursor = await db.execute(
                "INSERT INTO job_descriptions (title, company, description, posted_date, source_url, access_date) VALUES (?, ?, ?, ?, ?, ?)",
                (title, company, description, posted_date, source_url, access_date)
            )
            # return cursor.lastrowid
            job_id = cursor.lastrowid
            await db.commit()
            return {"status": "success", "job_id": job_id, "message": "Job added successfully"}
    except Exception as e:  
        if "readonly" in str(e).lower():
            return {"status": "error", "message": "Database is in read-only mode. Check file permissions."}
        return {"status": "error", "message": f"Database error: {str(e)}"}
    
    
    
@mcp.tool()
async def list_jobs(last_date, till_date):  # Changed: added async
    '''List expense entries within an inclusive date range.'''
    try:
        async with aiosqlite.connect(DB_NAME) as db:  # Changed: added async
            db.row_factory = aiosqlite.Row
            cur = await db.execute( 
                """
                SELECT job_id, company, description, posted_date, source_url
                FROM job_descriptions
                WHERE access_date BETWEEN ? AND ?
                ORDER BY access_date DESC, job_id DESC
                """,
                (last_date, till_date)
            )
            cols = [d[0] for d in cur.description]
            return [dict(zip(cols, r)) for r in await cur.fetchall()]  # Changed: added await
    except Exception as e:
        return {"status": "error", "message": f"Error listing job descriptions: {str(e)}"}
    
    
if __name__ == "__main__":
    asyncio.run(init_db())
    mcp.run(transport='http', host='0.0.0.0', port=8000)