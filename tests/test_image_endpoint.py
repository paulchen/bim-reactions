import json
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen

import pytest
from werkzeug.serving import make_server

from bim_reactions.app import create_app

FIXTURES = Path(__file__).parent / "fixtures"
RIDES = FIXTURES / "rides"
EXPECTED = json.loads(
    (FIXTURES / "expected_reactions.json").read_text(encoding="utf-8")
)


@pytest.fixture(scope="module")
def server_url():
    app = create_app("rider_01", {"rider_02": "turbowhitedrops"})
    with make_server("127.0.0.1", 0, app) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def test_fixture_ids_match_expected_responses():
    assert {path.stem for path in RIDES.glob("*.json")} == set(EXPECTED)


@pytest.mark.parametrize("ride_id", sorted(EXPECTED))
def test_image_reactions(server_url, ride_id):
    payload = (RIDES / f"{ride_id}.json").read_bytes()
    assert str(json.loads(payload)["ride_id"]) == ride_id
    request = Request(
        f"{server_url}/image?keyword=bimride",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=5) as response:
        assert response.status == 200
        assert response.headers.get_content_type() == "application/json"
        assert json.load(response) == EXPECTED[ride_id]


@pytest.mark.parametrize(
    ("path", "payload", "expected"),
    [
        (
            "/text",
            {
                "text": "All vehicles in the fixed coupling now belong to alice!",
                "username": "bot",
            },
            ["heart_eyes"],
        ),
        (
            "/image?keyword=bimride",
            {
                "ride_id": 1,
                "company": "wl",
                "rider_username": "alice",
                "vehicles": [
                    {
                        "coupling_mode": "ridden",
                        "vehicle_number": "100",
                        "highlight_coupled_rides": False,
                        "other_same_last": {
                            "rider_username": "rider_01",
                            "ride": {"timestamp": "2026-01-01T12:00:00Z"},
                        },
                    }
                ],
            },
            ["heart_eyes"],
        ),
    ],
)
def test_configured_username(path, payload, expected):
    client = create_app("alice", {"rider_02": "turbowhitedrops"}).test_client()
    response = client.post(path, json=payload)
    assert response.status_code == 200
    assert response.json == expected


@pytest.mark.parametrize(
    ("mapping", "expected"),
    [
        ({"rider_02": "wave", "another_rider": "sparkles"}, ["wave"]),
        ({}, ["thumbsup"]),
    ],
)
def test_configured_rider_reactions(mapping, expected):
    client = create_app("rider_01", mapping).test_client()
    response = client.post(
        "/image?keyword=bimride",
        data=(RIDES / "24602.json").read_bytes(),
        content_type="application/json",
    )
    assert response.status_code == 200
    assert response.json == expected


@pytest.mark.parametrize(
    "changes",
    [
        {"vehicles": None},
        {"rider_username": None},
        {"relative_time": "yesterday"},
        {"relative_time": "2026-01-01T12:00:00"},
        {"vehicles": [{"coupling_mode": "ridden", "vehicle_number": "unknown"}]},
        {
            "vehicles": [
                {
                    "coupling_mode": "ridden",
                    "vehicle_number": "123",
                    "other_same_last": [],
                }
            ]
        },
    ],
)
def test_unusable_ride_returns_no_reactions(changes):
    payload = json.loads((RIDES / "24616.json").read_bytes())
    payload.update(changes)
    client = create_app("rider_01", {}).test_client()
    response = client.post("/image?keyword=bimride", json=payload)
    assert response.status_code == 200
    assert response.json == []


def test_all_vehicles_must_match_producer_schema():
    payload = json.loads((RIDES / "24602.json").read_bytes())
    vehicle = payload["vehicles"][0]
    malformed = {**vehicle, "my_same_last": {"timestamp": 123}}
    client = create_app("rider_01", {"rider_02": "wave"}).test_client()

    payload["vehicles"] = [{**malformed, "coupling_mode": "fixed-coupling"}, vehicle]
    assert client.post("/image?keyword=bimride", json=payload).json == []

    payload["vehicles"] = [malformed, vehicle]
    assert client.post("/image?keyword=bimride", json=payload).json == []


def test_wl_accepts_alphanumeric_vehicle_number():
    payload = json.loads((RIDES / "24602.json").read_bytes())
    payload["vehicles"][0]["vehicle_number"] = "A-12"
    client = create_app("rider_01", {"rider_02": "wave"}).test_client()
    response = client.post("/image?keyword=bimride", json=payload)
    assert response.status_code == 200
    assert response.json == ["wave"]


@pytest.mark.parametrize(
    "changes",
    [
        {"coupling_mode": "R"},
        {"highlight_coupled_rides": 1},
        {"my_same_count": 2**63},
        {"other_coupled_count": "0"},
        {"other_coupled_last": {"rider_username": "alice", "ride": {"timestamp": 123}}},
    ],
)
def test_invalid_vehicle_fields_reject_ride(changes):
    payload = json.loads((RIDES / "24602.json").read_bytes())
    payload["vehicles"][0].update(changes)
    client = create_app("rider_01", {}).test_client()
    assert client.post("/image?keyword=bimride", json=payload).json == []


@pytest.fixture
def ride():
    return {
        "ride_id": 1,
        "company": "wl",
        "rider_username": "alice",
        "vehicles": [
            {
                "vehicle_number": "100",
                "coupling_mode": "ridden",
                "highlight_coupled_rides": False,
            }
        ],
    }


def assert_image_reactions(ride, expected):
    client = create_app("alice", {}).test_client()
    response = client.post("/image?keyword=bimride", json=ride)
    assert response.status_code == 200
    assert response.json == expected


@pytest.mark.parametrize("modes", [[], ["explicit", "fixed-coupling"]])
def test_no_ridden_vehicle(ride, modes):
    vehicle = ride["vehicles"][0]
    ride["vehicles"] = [dict(vehicle, coupling_mode=mode) for mode in modes]
    assert_image_reactions(ride, [])


@pytest.mark.parametrize(
    ("relative_time", "expected"),
    [
        (None, []),
        ("2026-01-01T00:00:00Z", ["recycle"]),
        ("2026-01-01T00:00:01Z", ["repeat_one"]),
        ("2026-01-01T23:59:59Z", ["repeat_one"]),
        ("2026-01-02T00:00:00Z", ["recycle"]),
    ],
)
def test_repeat_ride_timing(ride, relative_time, expected):
    ride["vehicles"][0]["my_same_last"] = {"timestamp": "2026-01-01T00:00:00Z"}
    ride["relative_time"] = relative_time
    assert_image_reactions(ride, expected)


def test_repeat_ride_without_personal_timestamp(ride):
    ride["relative_time"] = "2026-01-02T00:00:00Z"
    ride["vehicles"][0]["other_same_last"] = {
        "rider_username": "alice",
        "ride": {"timestamp": "2026-01-01T00:00:00Z"},
    }
    assert_image_reactions(ride, [])


@pytest.mark.parametrize(
    ("number", "extra"),
    [
        ("318", ["airplane"]),
        ("319", ["airplane"]),
        ("321", ["airplane"]),
        ("707", ["airplane"]),
        ("717", ["airplane"]),
        ("737", ["airplane"]),
        ("747", ["airplane"]),
        ("757", ["airplane", "prime"]),
        ("767", ["airplane"]),
        ("777", ["airplane"]),
        ("787", ["airplane", "prime"]),
        ("797", ["airplane", "prime"]),
        ("121", ["red_car"]),
        ("222", ["red_car"]),
        ("323", ["red_car"]),
        ("424", ["red_car"]),
        ("525", ["red_car"]),
        ("626", ["red_car", "backbox"]),
        ("828", ["red_car"]),
        ("929", ["red_car", "prime"]),
        ("0", []),
        ("1", ["backbox"]),
        ("51", ["backbox"]),
        ("52", []),
        ("600", []),
        ("601", ["prime", "backbox"]),
        ("701", ["prime", "backbox"]),
        ("702", []),
    ],
)
def test_wl_vehicle_number_reactions(ride, number, extra):
    ride["vehicles"][0]["vehicle_number"] = number
    assert_image_reactions(ride, ["tada", *extra])
