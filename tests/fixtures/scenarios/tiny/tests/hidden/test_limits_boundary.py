from app.limits import within_limit


def test_exactly_at_limit():
    assert within_limit(10, 10)
