import pytest


@pytest.fixture
def team(client, auth_headers):

    # 1. Organization creation
    response = client.post(
        "/organizations",
        json={"name": "Test Organization"},
        headers=auth_headers
    )

    assert response.status_code == 201

    organization_id = response.json()["id"]

    base_url = f"/organizations/{organization_id}"

    # 2. Project creation
    response = client.post(
        f"{base_url}/projects",
        json={"name": "Test Project"},
        headers=auth_headers
    )

    assert response.status_code == 201

    project_id = response.json()["id"]

    project_url = f"{base_url}/projects/{project_id}"
    tasks_url = f"{project_url}/tasks"

    # 3. Task creation
    response = client.post(
        tasks_url,
        json={"title": "Test Task"},
        headers=auth_headers
    )

    assert response.status_code == 201

    task_id = response.json()["id"]

    # 4. Register another user
    response = client.post(
        "/users/register",
        json={
            "full_name": "Test Member",
            "email": "member@example.com",
            "password": "MemberPassword123!"
        }
    )

    assert response.status_code == 201

    # 5. Add user to organization
    response = client.post(
        f"{base_url}/members",
        json={
            "email": "member@example.com",
            "role": "member"
        },
        headers=auth_headers
    )

    assert response.status_code == 201

    membership_id = response.json()["id"]

    # 6. Login as regular member
    response = client.post(
        "/auth/login",
        json={
            "email": "member@example.com",
            "password": "MemberPassword123!"
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    member_headers = {
        "Authorization": f"Bearer {token}"
    }

    return {
        "owner_headers": auth_headers,
        "member_headers": member_headers,
        "membership_id": membership_id,
        "organization_url": base_url,
        "project_url": project_url,
        "tasks_url": tasks_url,
        "task_url": f"{tasks_url}/{task_id}"
    }

def test_organization_isolation(client, team):

    # Member creates a separate organization
    response = client.post(
        "/organizations",
        json={"name": "Private Organization"},
        headers=team["member_headers"]
    )

    assert response.status_code == 201

    organization_id = response.json()["id"]

    # Original owner tries accessing that organization
    response = client.get(
        f"/organizations/{organization_id}/projects",
        headers=team["owner_headers"]
    )

    assert response.status_code == 404


def test_member_permissions(client, team):

    # Members can read tasks
    response = client.get(
        team["tasks_url"],
        headers=team["member_headers"]
    )

    assert response.status_code == 200

    # Members cannot create projects
    response = client.post(
        f'{team["organization_url"]}/projects',
        json={"name": "Unauthorized Project"},
        headers=team["member_headers"]
    )

    assert response.status_code == 403

    # Members cannot create tasks
    response = client.post(
        team["tasks_url"],
        json={"title": "Unauthorized Task"},
        headers=team["member_headers"]
    )

    assert response.status_code == 403


def test_task_assignment(client, team):

    # Unassigned member cannot update status
    response = client.patch(
        f'{team["task_url"]}/status',
        json={"status": "in_progress"},
        headers=team["member_headers"]
    )

    assert response.status_code == 403

    # Owner assigns the task to the member
    response = client.patch(
        f'{team["task_url"]}/assignment',
        json={
            "assignee_membership_id": team["membership_id"]
        },
        headers=team["owner_headers"]
    )

    assert response.status_code == 200

    assert (
        response.json()["assignee_membership_id"]
        == team["membership_id"]
    )

    # Assigned member can now update the status
    response = client.patch(
        f'{team["task_url"]}/status',
        json={"status": "in_progress"},
        headers=team["member_headers"]
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


def test_task_status_transitions(client, team):

    status_url = f'{team["task_url"]}/status'

    # Invalid transition: todo directly to done
    response = client.patch(
        status_url,
        json={"status": "done"},
        headers=team["owner_headers"]
    )

    assert response.status_code == 409

    # Perform valid transitions
    for status in ["in_progress", "review", "done"]:

        response = client.patch(
            status_url,
            json={"status": status},
            headers=team["owner_headers"]
        )

        assert response.status_code == 200
        assert response.json()["status"] == status


def test_comment_ownership(client, team):

    comments_url = f'{team["task_url"]}/comments'

    # Member creates a comment
    response = client.post(
        comments_url,
        json={"content": "My first comment"},
        headers=team["member_headers"]
    )

    assert response.status_code == 201

    comment_id = response.json()["id"]

    comment_url = f"{comments_url}/{comment_id}"

    # Owner cannot edit another user's comment
    response = client.patch(
        comment_url,
        json={"content": "Unauthorized edit"},
        headers=team["owner_headers"]
    )

    assert response.status_code == 403

    # Owner cannot delete another user's comment
    response = client.delete(
        comment_url,
        headers=team["owner_headers"]
    )

    assert response.status_code == 403

    # Author can edit their own comment
    response = client.patch(
        comment_url,
        json={"content": "Updated comment"},
        headers=team["member_headers"]
    )

    assert response.status_code == 200

    assert response.json()["content"] == "Updated comment"

    # Author can delete their own comment
    response = client.delete(
        comment_url,
        headers=team["member_headers"]
    )

    assert response.status_code == 204


def test_archived_project(client, team):

    # Archive project
    response = client.patch(
        team["project_url"],
        json={"is_archived": True},
        headers=team["owner_headers"]
    )

    assert response.status_code == 200
    assert response.json()["is_archived"] is True

    # Attempt to create a task
    response = client.post(
        team["tasks_url"],
        json={"title": "New Task"},
        headers=team["owner_headers"]
    )

    assert response.status_code == 409

    # Existing tasks remain readable
    response = client.get(
        team["tasks_url"],
        headers=team["owner_headers"]
    )

    assert response.status_code == 200


def test_dashboard(client, team):

    response = client.get(
        f'{team["organization_url"]}/dashboard',
        headers=team["member_headers"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_projects"] == 1
    assert data["active_projects"] == 1
    assert data["archived_projects"] == 0

    assert data["total_tasks"] == 1
    assert data["completed_tasks"] == 0

    assert data["tasks_by_status"]["todo"] == 1


