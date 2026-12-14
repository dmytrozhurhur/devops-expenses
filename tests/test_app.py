"""Перевірка API та моделі."""


def test_model_accuracy_is_reasonable(metrics):
    # Категорій шість, тож вгадування навмання дало б близько 0.17
    assert metrics["accuracy"] > 0.5


def test_predict_returns_category(client):
    response = client.post("/predict", json={"description": "квиток на метро"})
    assert response.status_code == 200
    assert response.json()["category"] == "Транспорт"


def test_predict_rejects_empty_description(client):
    assert client.post("/predict", json={"description": ""}).status_code == 422


def test_create_and_list_expense(client):
    created = client.post(
        "/expenses", json={"amount": 25.5, "category": "Їжа", "description": "кава"}
    )
    assert created.status_code == 201
    ids = [item["id"] for item in client.get("/expenses").json()]
    assert created.json()["id"] in ids
