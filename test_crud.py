import asyncio
from database import (
    init_db, 
    add_job, get_jobs, update_job, delete_job,
    add_skill, get_skills_by_job, 
    add_resource, get_resources_by_skill,
    add_project_idea, get_project_ideas
)

async def test_crud():
    print("Initializing DB...")
    await init_db()

    # --- Job Description ---
    print("\nTesting Job Description CRUD...")
    job_id = await add_job("Software Engineer", "Tech Corp", "Develop software", "2023-10-27", "http://example.com")
    print(f"Added Job ID: {job_id}")
    
    jobs = await get_jobs()
    print(f"Jobs: {jobs}")
    
    updated_job = await update_job(job_id, title="Senior Software Engineer")
    print(f"Updated Job: {updated_job}")

    # --- Extracted Skill ---
    print("\nTesting Extracted Skill CRUD...")
    skill_id = await add_skill(job_id, "Python", "Backend", "High")
    print(f"Added Skill ID: {skill_id}")
    
    skills = await get_skills_by_job(job_id)
    print(f"Skills for Job {job_id}: {skills}")

    # --- Learning Resource ---
    print("\nTesting Learning Resource CRUD...")
    resource_id = await add_resource(skill_id, "Course", "Advanced Python", "http://udemy.com")
    print(f"Added Resource ID: {resource_id}")
    
    resources = await get_resources_by_skill(skill_id)
    print(f"Resources for Skill {skill_id}: {resources}")

    # --- Project Idea ---
    print("\nTesting Project Idea CRUD...")
    project_id = await add_project_idea([skill_id], "Medium", "Build a web scraper")
    print(f"Added Project ID: {project_id}")
    
    projects = await get_project_ideas()
    print(f"Projects: {projects}")

    # Cleanup (Optional)
    # await delete_job(job_id)
    # await delete_skill(skill_id)
    # ...

if __name__ == "__main__":
    asyncio.run(test_crud())
