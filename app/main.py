from fastapi import FastAPI

from app.core.config import settings
from app.routers import health, users, auth, organizations, memberships, projects, tasks, dashboard

app = FastAPI(
    title=settings.app_name,
    description="Team Project and Workflow Management Platform",
    version=settings.app_version,
    debug=settings.debug
)

app.include_router(health.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(memberships.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)


@app.get("/")
def root():
    return {
        "message": "Welcome to TeamFlow API"
    }