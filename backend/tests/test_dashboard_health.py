def test_dashboard_stats_are_database_backed(client, auth_headers):
    response = client.get("/api/dashboard/stats", headers=auth_headers)
    assert response.status_code == 200
    stats = response.json()
    assert stats["total_patients"] == 30
    assert stats["total_doctors"] == 15
    assert stats["total_departments"] == 14
    assert stats["total_appointments"] == 50
    assert len(stats["recent_registrations"]) == 5
    assert len(stats["recent_appointments"]) == 5
    assert stats["department_stats"]


def test_health_reports_sqlite_and_seed_diagnostics(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "sqlite"
    assert body["tables"]["missing_tables"] == []
    assert body["seed"]["patients"] == 30
