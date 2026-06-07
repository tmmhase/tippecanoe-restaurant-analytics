"""API tests for restaurant endpoints."""

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_list_restaurants_empty(client):
    response = client.get("/restaurants")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_restaurants_with_data(client, sample_restaurant, sample_risk_score):
    response = client.get("/restaurants")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["name"] == "Test Grill"
    assert data[0]["city"] == "Lafayette"


def test_get_restaurant(client, sample_restaurant, sample_inspections):
    rid = sample_restaurant.restaurant_id
    response = client.get(f"/restaurants/{rid}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Grill"
    assert len(data["inspections"]) == 3


def test_get_restaurant_not_found(client):
    response = client.get("/restaurants/99999")
    assert response.status_code == 404


def test_filter_restaurants_by_city(client, sample_restaurant):
    response = client.get("/restaurants?city=Lafayette")
    assert response.status_code == 200
    assert all(r["city"] == "Lafayette" for r in response.json())


def test_search_restaurants(client, sample_restaurant):
    response = client.get("/restaurants?search=Grill")
    assert response.status_code == 200
    assert len(response.json()) >= 1
