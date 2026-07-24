"""
Tests for task CRUD, filtering/search/pagination, completion, and
dashboard statistics.
"""


def test_create_task(client, auth_headers):
    response = client.post(
        "/api/v1/tasks",
        headers=auth_headers,
        json={"title": "Read chapter 4", "category": "revision", "priority": "high"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Read chapter 4"
    assert body["status"] == "pending"


def test_create_task_requires_valid_title(client, auth_headers):
    response = client.post(
        "/api/v1/tasks",
        headers=auth_headers,
        json={"title": "a"},  # too short
    )
    assert response.status_code == 422


def test_get_update_delete_task_lifecycle(client, auth_headers):
    create = client.post(
        "/api/v1/tasks",
        headers=auth_headers,
        json={"title": "Lifecycle task", "category": "assignment"},
    )
    task_id = create.json()["id"]

    get_resp = client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Lifecycle task"

    update_resp = client.put(
        f"/api/v1/tasks/{task_id}",
        headers=auth_headers,
        json={"title": "Updated title", "priority": "high"},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["title"] == "Updated title"
    assert update_resp.json()["priority"] == "high"

    delete_resp = client.delete(f"/api/v1/tasks/{task_id}", headers=auth_headers)
    assert delete_resp.status_code == 204

    missing_resp = client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)
    assert missing_resp.status_code == 404


def test_mark_task_completed(client, auth_headers):
    create = client.post(
        "/api/v1/tasks",
        headers=auth_headers,
        json={"title": "Finish lab report"},
    )
    task_id = create.json()["id"]

    complete_resp = client.patch(f"/api/v1/tasks/{task_id}/complete", headers=auth_headers)
    assert complete_resp.status_code == 200
    body = complete_resp.json()
    assert body["status"] == "completed"
    assert body["completed_at"] is not None


def test_search_and_filter_tasks(client, auth_headers):
    client.post(
        "/api/v1/tasks",
        headers=auth_headers,
        json={"title": "Unique searchable title", "category": "exam", "priority": "low"},
    )
    client.post(
        "/api/v1/tasks",
        headers=auth_headers,
        json={"title": "Unrelated task", "category": "personal", "priority": "medium"},
    )

    search_resp = client.get(
        "/api/v1/tasks", headers=auth_headers, params={"search": "searchable"}
    )
    assert search_resp.status_code == 200
    results = search_resp.json()["items"]
    assert len(results) >= 1
    assert all("searchable" in t["title"].lower() for t in results)

    filter_resp = client.get(
        "/api/v1/tasks", headers=auth_headers, params={"category": "exam"}
    )
    assert filter_resp.status_code == 200
    assert all(t["category"] == "exam" for t in filter_resp.json()["items"])


def test_pagination(client, auth_headers):
    for i in range(5):
        client.post(
            "/api/v1/tasks",
            headers=auth_headers,
            json={"title": f"Paginated task {i}"},
        )

    response = client.get(
        "/api/v1/tasks", headers=auth_headers, params={"page": 1, "page_size": 2}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 1
    assert body["page_size"] == 2
    assert len(body["items"]) == 2
    assert body["total"] >= 5


def test_dashboard_stats(client, auth_headers):
    create = client.post(
        "/api/v1/tasks",
        headers=auth_headers,
        json={"title": "Stats task", "priority": "high"},
    )
    task_id = create.json()["id"]
    client.patch(f"/api/v1/tasks/{task_id}/complete", headers=auth_headers)

    response = client.get("/api/v1/tasks/dashboard", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["total_tasks"] >= 1
    assert body["completed_tasks"] >= 1
    assert 0 <= body["completion_rate"] <= 100
