from fastapi.testclient import TestClient
from app.main import app


def test_full_buildwise_backend_workflow():
    with TestClient(app) as client:
        # 1. Health check
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        # 2. Demo login
        r = client.post("/api/v1/auth/login", json={"email": "demo@buildwise.ai", "password": "BuildWise@2026"})
        assert r.status_code == 200
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. List seeded projects & fetch dashboard
        r = client.get("/api/v1/projects", headers=headers)
        assert r.status_code == 200
        projects = r.json()
        assert len(projects) >= 1
        pid = projects[0]["id"]

        # 4. Generate AI Architectural Designs (Compact, Balanced, Spacious)
        r = client.post(
            "/api/v1/design/generate",
            headers=headers,
            json={"project_id": pid, "plot_width_ft": 30, "plot_length_ft": 40, "floors": 2, "bedrooms": 3, "bathrooms": 3},
        )
        assert r.status_code == 200
        designs = r.json()
        assert len(designs) == 3
        assert "<svg" in designs[0]["floor_plans"][0]["svg_markup"]

        # 5. Vastu & Panchanga
        r = client.post("/api/v1/vastu/analyze", headers=headers, json={"project_id": pid, "kitchen_location": "Southeast", "language": "kn"})
        assert r.status_code == 200
        assert r.json()["overall_score"] > 0

        r = client.post("/api/v1/panchanga/calculate", headers=headers, json={"project_id": pid, "location_name": "Bengaluru", "language": "hi"})
        assert r.status_code == 200
        assert "tithi" in r.json()["panchanga_data"]
        assert len(r.json()["auspicious_dates"]) > 0

        # 6. Location Intelligence
        r = client.post("/api/v1/location/analyze", headers=headers, json={"project_id": pid, "latitude": 12.9121, "longitude": 77.6446, "city": "Bengaluru"})
        assert r.status_code == 200
        assert r.json()["accessibility_score"] > 0

        # 7. Cost Estimation Engine (20 line items A..T)
        r = client.post("/api/v1/cost/estimate", headers=headers, json={"project_id": pid, "city": "Bengaluru", "plot_size_sqft": 1200, "built_up_area_sqft": 1800, "floors": 2})
        assert r.status_code == 200
        assert len(r.json()["line_items"]) == 20
        assert len(r.json()["material_quantities"]) >= 5

        # 8. Financial Intelligence
        r = client.post("/api/v1/finance/analyze", headers=headers, json={"project_id": pid, "total_savings": 1500000, "current_available_cash": 400000, "monthly_income": 145000, "monthly_expenses": 50000, "construction_budget": 3800000})
        assert r.status_code == 200
        assert len(r.json()["plans"]) == 3

        # 9. Properties & Home vs Flat vs Plot
        r = client.get("/api/v1/properties/listings")
        assert r.status_code == 200
        listings = r.json()
        assert len(listings) >= 3
        r = client.post("/api/v1/properties/compare", headers=headers, json={"project_id": pid, "property_ids": [listings[0]["id"], listings[1]["id"], listings[2]["id"]]})
        assert r.status_code == 200
        assert len(r.json()["items"]) == 3

        r = client.post("/api/v1/properties/home-vs-flat", headers=headers, json={"project_id": pid, "city": "Bengaluru"})
        assert r.status_code == 200
        assert len(r.json()["options"]) == 5

        # 10. Industrial Planner
        r = client.post("/api/v1/industrial/plan", headers=headers, json={"project_id": pid, "land_width_ft": 100, "land_length_ft": 150})
        assert r.status_code == 200
        assert "<svg" in r.json()["svg_layout"]

        # 11. Project Manager (25 stages + expense + diary)
        r = client.get(f"/api/v1/pm/project/{pid}", headers=headers)
        assert r.status_code == 200
        assert len(r.json()["tasks"]) == 25

        # 12. AI Assistant
        r = client.post("/api/v1/assistant/chat", headers=headers, json={"project_id": pid, "message": "How much cement is required for my project?", "language": "en"})
        assert r.status_code == 200
        assert "cement" in r.json()["reply"].lower()

        # 13. PDF, Excel, CSV Reports
        for fmt in ["pdf", "xlsx", "csv"]:
            r = client.get(f"/api/v1/reports/{pid}/export/{fmt}", headers=headers)
            assert r.status_code == 200
            assert len(r.content) > 100
