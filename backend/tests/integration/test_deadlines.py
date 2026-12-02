from datetime import timedelta


def window(now, start_days, end_days, **extra):
    return {
        "start": (now + timedelta(days=start_days)).isoformat(),
        "end": (now + timedelta(days=end_days)).isoformat(),
        **extra,
    }


async def test_deadline_calendar_separates_fixed_and_rolling(client, records):
    now = records
    response = await client.get("/api/v1/deadlines", params=window(now, -30, 30))
    assert response.status_code == 200, response.text
    body = response.json()
    # Expired, draft, archived and unknown-deadline entries are excluded by default.
    assert [item["slug"] for item in body["fixed"]] == ["alpha", "epsilon"]
    assert [item["slug"] for item in body["rolling"]] == ["beta"]
    assert body["truncated"] is False

    with_expired = await client.get(
        "/api/v1/deadlines", params=window(now, -30, 30, include_expired="true")
    )
    assert [item["slug"] for item in with_expired.json()["fixed"]] == ["gamma", "alpha", "epsilon"]

    # The end bound is exclusive.
    narrow = await client.get("/api/v1/deadlines", params=window(now, 0, 7))
    assert [item["slug"] for item in narrow.json()["fixed"]] == ["alpha"]


async def test_deadline_window_is_validated_and_bounded(client, records):
    now = records
    for params in (
        window(now, 10, 1),
        window(now, 0, 401),
        {"start": "2027-01-01", "end": "2027-02-01"},
        {"start": now.isoformat()},
    ):
        response = await client.get("/api/v1/deadlines", params=params)
        assert response.status_code == 422, params
        assert response.json()["error"]["code"] == "validation_error"
