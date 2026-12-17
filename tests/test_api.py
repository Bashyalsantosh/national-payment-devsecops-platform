from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_payment():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": "1500.00",
            "currency": "NPR",
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"


def test_reject_same_sender_receiver():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "CUSTOMER001",
            "amount": "500",
            "currency": "NPR",
        },
    )

    assert response.status_code == 400


def test_reject_negative_amount():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": "-500",
            "currency": "NPR",
        },
    )

    assert response.status_code == 422


def test_reject_zero_amount():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": "0",
            "currency": "NPR",
        },
    )
    assert response.status_code == 422


def test_reject_unsupported_currency():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": "500",
            "currency": "USD",
        },
    )
    assert response.status_code == 422


def test_reject_excess_decimal_places():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": "100.123",
            "currency": "NPR",
        },
    )
    assert response.status_code == 422


def test_reject_extra_request_fields():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": "500",
            "currency": "NPR",
            "admin": True,
        },
    )
    assert response.status_code == 422


def test_reject_blank_sender_id():
    response = client.post(
        "/payments",
        json={
            "sender_id": "   ",
            "receiver_id": "MERCHANT001",
            "amount": "500",
            "currency": "NPR",
        },
    )
    assert response.status_code == 422
