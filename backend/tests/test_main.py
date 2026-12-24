from datetime import datetime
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


def test_delete_transaction(client):
    transaction_data = {
        "title": "Temporary Expense",
        "amount": 300,
        "type": "expense",
        "category": "Testing",
        "transaction_date": "2026-12-23T15:00:00"
    }

    create_response = client.post(
        "/transactions/",
        json=transaction_data
    )

    transaction_id = create_response.json()["id"]

    response = client.delete(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Transaction deleted successfully",
        "id": transaction_id
    }

    # Verify that the transaction no longer exists
    get_response = client.get(
        f"/transactions/{transaction_id}"
    )

    assert get_response.status_code == 404



def test_filter_transactions_by_type(client):
    transactions = [
        {
            "title": "Salary",
            "amount": 30000,
            "type": "income",
            "category": "Work",
            "transaction_date": "2026-12-01T09:00:00"
        },
        {
            "title": "Groceries",
            "amount": 1500,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-02T10:00:00"
        },
        {
            "title": "Freelance",
            "amount": 5000,
            "type": "income",
            "category": "Work",
            "transaction_date": "2026-12-03T11:00:00"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get("/transactions/?type=income")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert all(item["type"] == "income" for item in data)


def test_filter_transactions_by_category(client):
    transactions = [
        {
            "title": "Groceries",
            "amount": 1200,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-01T10:00:00"
        },
        {
            "title": "Movie",
            "amount": 500,
            "type": "expense",
            "category": "Entertainment",
            "transaction_date": "2026-12-02T18:00:00"
        },
        {
            "title": "Restaurant",
            "amount": 800,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-03T20:00:00"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/?category=Food"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert all(item["category"] == "Food" for item in data)



def test_filter_transactions_by_date_range(client):
    transactions = [
        {
            "title": "January Expense",
            "amount": 500,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-01T10:00:00"
        },
        {
            "title": "December Expense",
            "amount": 1000,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-15T12:00:00"
        },
        {
            "title": "January Next Month",
            "amount": 700,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2027-01-05T10:00:00"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={
            "start_date": "2026-12-01T00:00:00",
            "end_date": "2026-12-31T23:59:59"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert all(
        item["transaction_date"].startswith("2026-12")
        for item in data
    )


def test_search_transactions(client):
    transactions = [
        {
            "title": "Coffee",
            "amount": 150,
            "type": "expense",
            "category": "Food"
        },
        {
            "title": "Freelance Project",
            "amount": 8000,
            "type": "income",
            "category": "Work"
        },
        {
            "title": "Shopping",
            "amount": 2500,
            "type": "expense",
            "category": "Shopping"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={"search": "FREELANCE"}
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Freelance Project"

def test_monthly_summary(client):
    transactions = [
        {
            "title": "Salary",
            "amount": 30000,
            "type": "income",
            "category": "Salary",
            "transaction_date": "2026-12-05T10:00:00"
        },
        {
            "title": "Freelance",
            "amount": 5000,
            "type": "income",
            "category": "Work",
            "transaction_date": "2026-12-10T10:00:00"
        },
        {
            "title": "Groceries",
            "amount": 2000,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-15T10:00:00"
        },
        {
            "title": "Shopping",
            "amount": 1000,
            "type": "expense",
            "category": "Shopping",
            "transaction_date": "2026-11-15T10:00:00"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/summary/monthly",
        params={"year": 2026, "month": 12}
    )

    assert response.status_code == 200

    data = response.json()

    assert float(data["total_income"]) == 35000
    assert float(data["total_expenses"]) == 2000
    assert float(data["balance"]) == 33000

def test_create_transaction_with_invalid_amount(client):
    transaction = {
        "title": "Invalid Expense",
        "amount": -500,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_invalid_type(client):
    transaction = {
        "title": "Savings",
        "amount": 1000,
        "type": "saving",
        "category": "Other"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_without_title(client):
    transaction = {
        "amount": 500,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_filter_transactions_with_invalid_type(client):
    response = client.get(
        "/transactions/",
        params={"type": "saving"}
    )

    assert response.status_code == 422

def test_monthly_summary_with_invalid_month(client):
    response = client.get(
        "/summary/monthly",
        params={
            "year": 2026,
            "month": 15
        }
    )

    assert response.status_code == 422

def test_update_nonexistent_transaction(client):
    updated_data = {
        "title": "Updated Transaction",
        "amount": 500,
        "type": "expense",
        "category": "Food"
    }

    response = client.put(
        "/transactions/999999",
        json=updated_data
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"

def test_delete_nonexistent_transaction(client):
    response = client.delete("/transactions/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"

def test_create_transaction_with_empty_category(client):
    transaction = {
        "title": "Coffee",
        "amount": 150,
        "type": "expense",
        "category": ""
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_zero_amount(client):
    transaction = {
        "title": "Free Coffee",
        "amount": 0,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_long_title(client):
    transaction = {
        "title": "A" * 101,
        "amount": 500,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_long_category(client):
    transaction = {
        "title": "Groceries",
        "amount": 500,
        "type": "expense",
        "category": "A" * 51
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_empty_title(client):
    transaction = {
        "title": "",
        "amount": 500,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_too_many_decimal_places(client):
    transaction = {
        "title": "Coffee",
        "amount": 150.567,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_too_many_digits(client):
    transaction = {
        "title": "Large Transaction",
        "amount": 12345678901.00,
        "type": "expense",
        "category": "Other"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_invalid_date(client):
    transaction = {
        "title": "Coffee",
        "amount": 150,
        "type": "expense",
        "category": "Food",
        "transaction_date": "not-a-valid-date"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_without_amount(client):
    transaction = {
        "title": "Coffee",
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_without_type(client):
    transaction = {
        "title": "Coffee",
        "amount": 150,
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_without_category(client):
    transaction = {
        "title": "Coffee",
        "amount": 150,
        "type": "expense"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422

def test_create_transaction_with_default_date(client):
    transaction = {
        "title": "Coffee",
        "amount": 150,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 200

    data = response.json()

    assert data["transaction_date"] is not None

def test_monthly_summary_with_no_transactions(client):
    response = client.get(
        "/summary/monthly",
        params={"year": 2026, "month": 10}
    )

    assert response.status_code == 200

    data = response.json()

    assert float(data["total_income"]) == 0
    assert float(data["total_expenses"]) == 0
    assert float(data["balance"]) == 0

def test_monthly_summary_with_income_only(client):
    transaction = {
        "title": "Freelance Payment",
        "amount": 5000,
        "type": "income",
        "category": "Work",
        "transaction_date": "2026-09-10T10:00:00"
    }

    client.post("/transactions/", json=transaction)

    response = client.get(
        "/summary/monthly",
        params={"year": 2026, "month": 9}
    )

    assert response.status_code == 200

    data = response.json()

    assert float(data["total_income"]) == 5000
    assert float(data["total_expenses"]) == 0
    assert float(data["balance"]) == 5000

def test_monthly_summary_with_expenses_only(client):
    transaction = {
        "title": "Grocery Shopping",
        "amount": 2000,
        "type": "expense",
        "category": "Food",
        "transaction_date": "2026-08-10T10:00:00"
    }

    client.post("/transactions/", json=transaction)

    response = client.get(
        "/summary/monthly",
        params={"year": 2026, "month": 8}
    )

    assert response.status_code == 200

    data = response.json()

    assert float(data["total_income"]) == 0
    assert float(data["total_expenses"]) == 2000
    assert float(data["balance"]) == -2000

def test_search_transactions_with_no_results(client):
    response = client.get(
        "/transactions/",
        params={"search": "NonexistentTransaction"}
    )

    assert response.status_code == 200
    assert response.json() == []

def test_filter_transactions_by_type_and_category(client):
    transactions = [
        {
            "title": "Coffee",
            "amount": 150,
            "type": "expense",
            "category": "Food"
        },
        {
            "title": "Salary",
            "amount": 30000,
            "type": "income",
            "category": "Salary"
        },
        {
            "title": "Groceries",
            "amount": 1200,
            "type": "expense",
            "category": "Food"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={
            "type": "expense",
            "category": "Food"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert all(item["type"] == "expense" for item in data)
    assert all(item["category"] == "Food" for item in data)

def test_search_transactions_by_type(client):
    transactions = [
        {
            "title": "Freelance Project",
            "amount": 8000,
            "type": "income",
            "category": "Work"
        },
        {
            "title": "Freelance Shopping",
            "amount": 2000,
            "type": "expense",
            "category": "Shopping"
        },
        {
            "title": "Monthly Salary",
            "amount": 30000,
            "type": "income",
            "category": "Salary"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={
            "search": "Freelance",
            "type": "income"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Freelance Project"
    assert data[0]["type"] == "income"

def test_filter_transactions_by_category_and_date(client):
    transactions = [
        {
            "title": "Coffee",
            "amount": 150,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-05T10:00:00"
        },
        {
            "title": "Shopping",
            "amount": 500,
            "type": "expense",
            "category": "Shopping",
            "transaction_date": "2026-12-10T12:00:00"
        },
        {
            "title": "Groceries",
            "amount": 1200,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2027-01-05T10:00:00"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={
            "category": "Food",
            "start_date": "2026-12-01T00:00:00",
            "end_date": "2026-12-31T23:59:59"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Coffee"
    assert data[0]["category"] == "Food"

def test_filter_transactions_on_date_boundaries(client):
    transactions = [
        {
            "title": "Start Boundary",
            "amount": 100,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-01T00:00:00"
        },
        {
            "title": "Middle Transaction",
            "amount": 200,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-15T12:00:00"
        },
        {
            "title": "End Boundary",
            "amount": 300,
            "type": "expense",
            "category": "Food",
            "transaction_date": "2026-12-31T23:59:59"
        }
    ]

    for transaction in transactions:
        client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={
            "start_date": "2026-12-01T00:00:00",
            "end_date": "2026-12-31T23:59:59"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 3

    titles = {item["title"] for item in data}

    assert "Start Boundary" in titles
    assert "Middle Transaction" in titles
    assert "End Boundary" in titles


def test_invalid_date_range(client):
    response = client.get(
        "/transactions/",
        params={
            "start_date": "2026-12-25T00:00:00",
            "end_date": "2026-12-20T00:00:00"
        }
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "start_date cannot be later than end_date"
    )



def test_monthly_summary_uses_current_month_by_default(client):
    current_date = datetime.now()

    response = client.get("/summary/monthly")

    assert response.status_code == 200
    assert response.json()["year"] == current_date.year
    assert response.json()["month"] == current_date.month


def test_monthly_summary_uses_current_year_when_only_month_provided(client):
    current_date = datetime.now()

    response = client.get(
        "/summary/monthly",
        params={"month": 6}
    )

    assert response.status_code == 200
    assert response.json()["year"] == current_date.year
    assert response.json()["month"] == 6


def test_monthly_summary_uses_current_month_when_only_year_provided(client):
    current_date = datetime.now()

    response = client.get(
        "/summary/monthly",
        params={"year": 2025}
    )

    assert response.status_code == 200
    assert response.json()["year"] == 2025
    assert response.json()["month"] == current_date.month


# Additional edge-case tests

def test_create_transaction_with_whitespace_title(client):
    transaction = {
        "title": "   ",
        "amount": 150,
        "type": "expense",
        "category": "Food"
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422


def test_create_transaction_with_whitespace_category(client):
    transaction = {
        "title": "Coffee",
        "amount": 150,
        "type": "expense",
        "category": "   "
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 422


def test_create_transaction_strips_surrounding_whitespace(client):
    transaction = {
        "title": "  Coffee  ",
        "amount": 150,
        "type": "expense",
        "category": "  Food  "
    }

    response = client.post("/transactions/", json=transaction)

    assert response.status_code == 200
    assert response.json()["title"] == "Coffee"
    assert response.json()["category"] == "Food"


def test_filter_transactions_with_whitespace_category(client):
    response = client.get(
        "/transactions/",
        params={"category": "   "}
    )

    assert response.status_code == 422


def test_search_transactions_with_whitespace_query(client):
    response = client.get(
        "/transactions/",
        params={"search": "   "}
    )

    assert response.status_code == 422


def test_monthly_summary_for_december_9999(client):
    response = client.get(
        "/summary/monthly",
        params={"year": 9999, "month": 12}
    )

    assert response.status_code == 200
    assert response.json()["year"] == 9999
    assert response.json()["month"] == 12
    assert float(response.json()["total_income"]) == 0
    assert float(response.json()["total_expenses"]) == 0


def test_monthly_summary_rejects_year_above_9999(client):
    response = client.get(
        "/summary/monthly",
        params={"year": 10000, "month": 1}
    )

    assert response.status_code == 422


def test_filter_transactions_rejects_mixed_timezone_formats(client):
    response = client.get(
        "/transactions/",
        params={
            "start_date": "2026-12-01T00:00:00",
            "end_date": "2026-12-31T23:59:59+00:00"
        }
    )

    assert response.status_code == 422


def test_category_filter_ignores_surrounding_whitespace(client):
    transaction = {
        "title": "Groceries",
        "amount": 500,
        "type": "expense",
        "category": "Food"
    }

    client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={"category": "  Food  "}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "Food"


def test_search_ignores_surrounding_whitespace(client):
    transaction = {
        "title": "Coffee",
        "amount": 150,
        "type": "expense",
        "category": "Food"
    }

    client.post("/transactions/", json=transaction)

    response = client.get(
        "/transactions/",
        params={"search": "  Coffee  "}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Coffee"

