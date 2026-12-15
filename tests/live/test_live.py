"""Real MyBluray API. Excluded by default: run with `pytest -m network`.

These tests are the only ones that notice when the API changes shape (a renamed
field, a new required one). Keep them few: the service is free and shared.
"""

from typing import Any

import pytest

from jaquette import Client, NotFoundError, ServerError

from ..helpers import PRODUCT, SEARCH_ITEM, search_payload

BASE_URL = "https://mybluray.fr"


def _shape(data: dict[str, Any]) -> dict[str, str]:
    """Keys and JSON types of a payload, values ignored."""
    return {key: type(value).__name__ for key, value in data.items()}


@pytest.fixture(scope="module")
def client():
    with Client() as c:
        yield c


# --- The strict models still accept what the API sends -----------------------


def test_a_known_product_matches_the_strict_model(client):
    product = client.get_product("3333290016961")
    assert product.isbn == 3333290016961
    assert product.title
    assert product.barcode.startswith(b"\x89PNG")


def test_search_matches_the_strict_model(client):
    results = client.search("Breaking Bad")
    assert len(results) > 0
    assert all(item.isbn.isdigit() for item in results)


def test_media_filter_only_returns_that_media(client):
    results = client.search("Breaking Bad", media="Blu-ray")
    assert {item.media for item in results} <= {"Blu-ray"}


@pytest.mark.xfail(
    raises=ServerError,
    strict=True,
    reason="mybluray.fr renvoie 500 au lieu de 404 pour un EAN inconnu",
)
def test_an_unknown_barcode_is_not_found(client):
    with pytest.raises(NotFoundError):
        client.get_product("9999999999999")


# --- The offline fixtures still look like the real thing ---------------------
# The models ignore unknown fields, so a *new* field would go unnoticed above.
# Comparing raw shapes with the fixtures used by the offline tests catches added,
# removed, renamed and nullable fields: when one of these fails, update
# tests/helpers.py and the models together.


def _get_json(client: Client, path: str, **params: str) -> Any:
    resp = client._http.get(path, params=params or None)
    assert resp.status_code == 200, f"{resp.status_code}: {resp.text[:200]}"
    return resp.json()


def test_product_shape_matches_the_offline_fixture(client):
    raw = _get_json(client, "/api/product/3333290016961")
    assert _shape(raw) == _shape(PRODUCT)


def test_search_shape_matches_the_offline_fixture(client):
    raw = _get_json(client, "/api/search", q="Breaking Bad")
    assert _shape(raw) == _shape(search_payload(SEARCH_ITEM))
    assert _shape(raw["results"][0]) == _shape(SEARCH_ITEM)
