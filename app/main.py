from fastapi import FastAPI

from app.core.config import settings
from app.routers import health, users, auth, organizations, memberships, projects, tasks, dashboard
import logging

from app.core.logging_config import configure_logging

from app.core.exceptions import (
    register_exception_handlers
)

configure_logging()

logger = logging.getLogger(__name__)


app = FastAPI(
    title=settings.app_name,
    description="Team Project and Workflow Management Platform",
    version=settings.app_version,
    debug=settings.debug
)

register_exception_handlers(app)


app.include_router(health.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(memberships.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)

logger.info("TeamFlow application initialized")

@app.get("/")
def root():
    return {
        "message": "Welcome to TeamFlow API"
    }