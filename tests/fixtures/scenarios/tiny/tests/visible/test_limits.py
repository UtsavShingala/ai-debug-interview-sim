from app.limits import within_limit


def test_below_limit():
    assert within_limit(5, 10)
