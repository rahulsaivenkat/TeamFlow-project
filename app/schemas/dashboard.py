from pydantic import BaseModel


class DashboardResponse(BaseModel):
    total_projects: int
    active_projects: int
    archived_projects: int

    total_tasks: int
    completed_tasks: int
    overdue_tasks: int

    tasks_by_status: dict[str, int]