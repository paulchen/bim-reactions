import json
from pathlib import Path

import pytest
import schemathesis
from hypothesis import given, settings

from bim_reactions.app import create_app

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = schemathesis.openapi.from_path(ROOT / "openapi" / "reactions.yaml")
TEXT = SCHEMA["/text"]["POST"]
IMAGE = SCHEMA["/image"]["POST"]


@pytest.fixture(scope="module")
def app():
    return create_app("rider_01", {"rider_02": "turbowhitedrops"})


@settings(max_examples=25, derandomize=True, deadline=None)
@given(case=TEXT.as_strategy())
def test_text_request_contract(app, case):
    case.call_and_validate(app=app)


@settings(max_examples=25, derandomize=True, deadline=None)
@given(case=IMAGE.as_strategy(query={"keyword": "bimride"}))
def test_image_body_contract(app, case):
    case.call_and_validate(app=app)


def test_matching_text_response(app):
    case = TEXT.Case(
        body={"text": "sooo", "username": "rider_01"}, media_type="application/json"
    )
    assert case.call_and_validate(app=app).json() == ["turbowhitedrops"]


def test_matching_ride_response(app):
    ride = ROOT / "tests" / "fixtures" / "rides" / "24602.json"
    case = IMAGE.Case(
        query={"keyword": "bimride"},
        body=json.loads(ride.read_bytes()),
        media_type="application/json",
    )
    assert case.call_and_validate(app=app).json() == ["turbowhitedrops"]


def test_unknown_keyword_with_json_null(app):
    case = IMAGE.Case(
        query={"keyword": "health-check"}, body=None, media_type="application/json"
    )
    assert case.call_and_validate(app=app).json() == []


@pytest.mark.parametrize("keyword", ["", " ", "  ", "\t"])
def test_blank_keyword_contract(app, keyword):
    case = IMAGE.Case(
        query={"keyword": keyword}, body=None, media_type="application/json"
    )
    response = case.call_and_validate(app=app)
    assert response.status_code == 200
    assert response.json() == []
