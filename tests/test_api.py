from fastapi.testclient import TestClient

from app.main import app
from app.services.payment_service import idempotency_records, payments

client = TestClient(app)


def setup_function():
    payments.clear()
    idempotency_records.clear()


def make_payment(key="test-key-001", amount="1500.00"):
    return client.post(
        "/payments",
        headers={"Idempotency-Key": key},
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": amount,
            "currency": "NPR",
        },
    )


def test_root():
    response = client.get("/")
    assert response.status_code == 200


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_payment():
    response = make_payment()

    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"


def test_duplicate_payment_returns_original_result():
    first = make_payment()
    second = make_payment()

    assert first.status_code == 201
    assert second.status_code == 200
    assert first.json()["transaction_id"] == second.json()["transaction_id"]


def test_same_key_different_payload_returns_conflict():
    first = make_payment(amount="1500.00")
    second = make_payment(amount="2000.00")

    assert first.status_code == 201
    assert second.status_code == 409


def test_missing_idempotency_key():
    response = client.post(
        "/payments",
        json={
            "sender_id": "CUSTOMER001",
            "receiver_id": "MERCHANT001",
            "amount": "500",
            "currency": "NPR",
        },
    )

    assert response.status_code == 422


def test_reject_same_sender_receiver():
    response = client.post(
        "/payments",
        headers={"Idempotency-Key": "same-sender-test"},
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
        headers={"Idempotency-Key": "negative-test"},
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
        headers={"Idempotency-Key": "zero-test"},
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
        headers={"Idempotency-Key": "currency-test"},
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
        headers={"Idempotency-Key": "decimal-test"},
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
        headers={"Idempotency-Key": "extra-field-test"},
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
        headers={"Idempotency-Key": "blank-sender-test"},
        json={
            "sender_id": "   ",
            "receiver_id": "MERCHANT001",
            "amount": "500",
            "currency": "NPR",
        },
    )

    assert response.status_code == 422
