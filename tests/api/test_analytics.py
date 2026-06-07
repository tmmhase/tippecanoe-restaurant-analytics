"""API tests for analytics endpoints."""

def test_pass_rates(client, sample_restaurant, sample_inspections):
    response = client.get("/analytics/pass-rates")
    assert response.status_code == 200
    data = response.json()
    assert "overall_pass_rate" in data
    assert "total_inspections" in data
    assert data["total_inspections"] >= 3


def test_top_violations(client, sample_violations):
    response = client.get("/analytics/top-violations")
    assert response.status_code == 200
    data = response.json()
    assert "violations" in data
    assert data["total_violations"] >= 2


def test_trends(client, sample_inspections):
    response = client.get("/analytics/trends")
    assert response.status_code == 200
    data = response.json()
    assert "trends" in data
    assert "avg_inspections_per_year" in data


def test_hotspots(client, sample_restaurant, sample_violations, sample_inspections):
    response = client.get("/analytics/hotspots")
    assert response.status_code == 200
    data = response.json()
    assert "hotspots" in data


def test_kpis(client, sample_restaurant, sample_inspections, sample_risk_score):
    response = client.get("/analytics/kpis")
    assert response.status_code == 200
    data = response.json()
    assert data["open_restaurants"] >= 1
    assert data["total_inspections"] >= 3


def test_inspections_list(client, sample_inspections):
    response = client.get("/inspections")
    assert response.status_code == 200
    assert len(response.json()) >= 3


def test_inspection_detail(client, sample_inspections, sample_violations):
    insp_id = sample_inspections[1].inspection_id
    response = client.get(f"/inspections/{insp_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["result"] == "Fail"
    assert len(data["violations"]) == 2


def test_violations_list(client, sample_violations):
    response = client.get("/violations")
    assert response.status_code == 200
    assert len(response.json()) >= 2


def test_risk_scores(client, sample_risk_score):
    response = client.get("/risk-scores")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["risk_level"] == "Medium Risk"
