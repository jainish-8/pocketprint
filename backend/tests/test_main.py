
def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Pocketprint!",
        "status": "running"
    }



def test_create_transaction(client):
    transaction_data = {
        "title": "Lunch",
        "amount": 250.50,
        "type": "expense",
        "category": "Food",
        "transaction_date": "2026-12-23T13:30:00"
    }

    response = client.post(
        "/transactions/",
        json=transaction_data
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] is not None
    assert data["title"] == "Lunch"
    assert float(data["amount"]) == 250.50
    assert data["type"] == "expense"
    assert data["category"] == "Food"



def test_get_transactions(client):
    transaction_data = {
        "title": "Groceries",
        "amount": 1200,
        "type": "expense",
        "category": "Food",
        "transaction_date": "2026-12-23T10:00:00"
    }

    client.post("/transactions/", json=transaction_data)

    response = client.get("/transactions/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Groceries"
    assert data[0]["category"] == "Food"


def test_get_single_transaction(client):
    transaction_data = {
        "title": "Movie Tickets",
        "amount": 500.0,
        "type": "expense",
        "category": "Entertainment",
        "transaction_date": "2026-12-23T18:00:00"
    }

    create_response = client.post(
        "/transactions/",
        json=transaction_data
    )

    transaction_id = create_response.json()["id"]

    response = client.get(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == transaction_id
    assert data["title"] == "Movie Tickets"
    assert float(data["amount"]) == 500.0


def test_get_nonexistent_transaction(client):
    response = client.get("/transactions/999999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Transaction not found"
    }


def test_update_transaction(client):
    original_data = {
        "title": "Lunch",
        "amount": 250,
        "type": "expense",
        "category": "Food",
        "transaction_date": "2026-12-23T13:00:00"
    }

    create_response = client.post(
        "/transactions/",
        json=original_data
    )

    transaction_id = create_response.json()["id"]

    updated_data = {
        "title": "Dinner",
        "amount": 450,
        "type": "expense",
        "category": "Food",
        "transaction_date": "2026-12-23T20:00:00"
    }

    response = client.put(
        f"/transactions/{transaction_id}",
        json=updated_data
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == transaction_id
    assert data["title"] == "Dinner"
    assert float(data["amount"]) == 450.0
    assert data["type"] == "expense"
    assert data["category"] == "Food"

