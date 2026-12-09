import pytest


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_create_transfer(client):
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100.00
        }
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["customerId"] == 1
    assert data["recipientId"] == 1
    assert float(data["amount"]) == 100.00
    assert float(data["fee"]) == 3.00
    assert float(data["total"]) == 103.00
    assert data["status"] == "PENDING"

#  Validation test
def test_invalid_transfer_amount(client):
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 5.00
        }
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


@pytest.mark.parametrize("amount", ["not-a-number", "NaN", "Infinity"])
def test_invalid_transfer_amount_format(client, amount):
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": amount,
        },
    )

    assert response.status_code == 400
    assert "error" in response.get_json()