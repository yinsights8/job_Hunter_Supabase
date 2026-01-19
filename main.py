from httpx import AsyncClient
from supabase import acreate_client, create_async_client, AClient
import os
from dotenv import load_dotenv
from fastmcp import FastMCP
from typing import Optional, Dict, Any
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

load_dotenv()

mcp = FastMCP("JobHunter")

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]


_supabase: AsyncClient | None = None

async def get_supabase() -> AsyncClient:
    global _supabase
    if _supabase is None:
        _supabase = await acreate_client(SUPABASE_URL, SUPABASE_KEY)
    return _supabase

@mcp.tool()
async def add_job(
    title: str,
    company: Optional[str] = None,
    description: Optional[str] = None,
    posted_date: Optional[str] = None,
    source_url: Optional[str] = None,
    access_date: Optional[str] = None
    ):
    
    """
    Add the info about job along with the jobdescription
    """
    
    client = await get_supabase()
    try :
        response = await (
            client.table("job_descriptions").insert({
                "title": title,
                "company": company,
                "description": description,
                "posted_date": posted_date,
                "source_url": source_url,
                "access_date": access_date
                })
            .execute()
        )
    
        return {
            "status": "success", 
            "data": response.data
            }
    
    except Exception as e:
        return {
            "status": "error", 
            "message": str(e)
            }
    
    
@mcp.tool()
async def delete_job(job_id: int):
    """
    Delete the jd by job_id
    """
    
    client = await get_supabase()

    try:
        response = await (
            client
            .table("job_descriptions")
            .delete()
            .eq("job_id", job_id)
            .execute()
        )

        # response.data contains deleted rows (if any)
        if not response.data:
            return {
                "status": "not_found",
                "message": f"No job found with job_id={job_id}"
            }

        return {
            "status": "success",
            "deleted": response.data
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@mcp.tool()
async def get_jobs_list(from_date: str, to_date: str, limit: int = 20):
    """
    returns the list of job descriptions 
    """
    client = await get_supabase()

    response = await (
        client
        .table("job_descriptions")
        .select("job_id,title,company,created_at")
        .gte("access_date", from_date)   # DATE comparison
        .lte("access_date", to_date)   # DATE comparison
        .order("access_date", desc=True)
        .limit(limit)
        .execute()
    )

    return {"status": "success", "data": response.data}

if __name__ == "__main__":
    mcp.run(transport='http', host='0.0.0.0', port=8000)