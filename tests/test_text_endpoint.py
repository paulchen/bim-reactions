import pytest

from bim_reactions.app import create_app


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("alice unlocked *First ride*!", ["tada"]),
        ("All vehicles in the fixed coupling now belong to bob!", ["rage"]),
        (
            "alice is holding on to their monopoly over this fixed coupling!",
            ["recycle"],
        ),
        ("bob is holding on to their monopoly over this fixed coupling!", ["rage"]),
        ("The monopoly of alice in the fixed coupling has been broken!", ["rage"]),
        ("The monopoly of bob in the fixed coupling has been broken!", ["heart_eyes"]),
        ("See you at the next stop.", []),
    ],
)
def test_text_reactions(text, expected):
    client = create_app("alice", {}).test_client()
    response = client.post("/text", json={"text": text, "username": "bot"})

    assert response.status_code == 200
    assert response.json == expected
