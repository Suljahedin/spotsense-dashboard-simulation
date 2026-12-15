import pytest
from sqlmodel import Session, select

from app.database import SEED_SPOTS, init_db
from app.models import Spot


def test_init_db_seeds_only_once(engine):
    init_db(engine)
    init_db(engine)
    with Session(engine) as session:
        assert len(session.exec(select(Spot)).all()) == len(SEED_SPOTS)


def test_list_spots_sorted_by_label(client, make_spot):
    make_spot("B-01")
    make_spot("A-01", "occupied")
    response = client.get("/spots")
    assert response.status_code == 200
    assert [s["label"] for s in response.json()] == ["A-01", "B-01"]


def test_get_spot(client, make_spot):
    spot = make_spot("A-01")
    response = client.get(f"/spots/{spot['id']}")
    assert response.status_code == 200
    assert response.json() == spot


def test_get_missing_spot_returns_404(client):
    assert client.get("/spots/999").status_code == 404


def test_create_spot_strips_label_and_defaults_to_free(client):
    response = client.post("/spots", json={"label": "  C-07 "})
    assert response.status_code == 201
    assert response.json()["label"] == "C-07"
    assert response.json()["status"] == "free"


def test_create_duplicate_label_returns_409(client, make_spot):
    make_spot("A-01")
    assert client.post("/spots", json={"label": "A-01"}).status_code == 409


@pytest.mark.parametrize("label", ["", "   ", "TOO-LONG-LABEL", "A 12", "A_1", None])
def test_create_invalid_label_returns_422(client, label):
    assert client.post("/spots", json={"label": label}).status_code == 422


def test_create_invalid_status_returns_422(client):
    response = client.post("/spots", json={"label": "A-01", "status": "broken"})
    assert response.status_code == 422


def test_update_status(client, make_spot):
    spot = make_spot("A-01")
    response = client.patch(f"/spots/{spot['id']}", json={"status": "occupied"})
    assert response.status_code == 200
    assert response.json() == {**spot, "status": "occupied"}


def test_update_label(client, make_spot):
    spot = make_spot("A-01")
    response = client.patch(f"/spots/{spot['id']}", json={"label": "A-99"})
    assert response.status_code == 200
    assert response.json()["label"] == "A-99"


def test_update_to_own_label_is_allowed(client, make_spot):
    spot = make_spot("A-01")
    assert client.patch(f"/spots/{spot['id']}", json={"label": "A-01"}).status_code == 200


def test_update_to_taken_label_returns_409(client, make_spot):
    make_spot("A-01")
    spot = make_spot("A-02")
    assert client.patch(f"/spots/{spot['id']}", json={"label": "A-01"}).status_code == 409


def test_update_with_null_label_keeps_label(client, make_spot):
    spot = make_spot("A-01")
    response = client.patch(f"/spots/{spot['id']}", json={"label": None})
    assert response.status_code == 200
    assert response.json()["label"] == "A-01"


def test_update_missing_spot_returns_404(client):
    assert client.patch("/spots/999", json={"status": "free"}).status_code == 404


def test_delete_spot(client, make_spot):
    spot = make_spot("A-01")
    assert client.delete(f"/spots/{spot['id']}").status_code == 204
    assert client.get(f"/spots/{spot['id']}").status_code == 404


def test_delete_missing_spot_returns_404(client):
    assert client.delete("/spots/999").status_code == 404


def test_simulate_changes_at_least_one_spot_and_saves_it(client, make_spot):
    for i in range(1, 5):
        make_spot(f"A-0{i}")
    before = client.get("/spots").json()

    response = client.post("/spots/simulate")

    assert response.status_code == 200
    after = response.json()
    assert [s["label"] for s in after] == [s["label"] for s in before]
    assert after != before
    assert client.get("/spots").json() == after


def test_simulate_with_no_spots_returns_empty_list(client):
    response = client.post("/spots/simulate")
    assert response.status_code == 200
    assert response.json() == []
