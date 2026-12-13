from datetime import date
from availability import available

BOOKINGS = {"U-DEMO-1": [(date(2027, 1, 10), date(2027, 1, 12))]}


def test_unknown_unit_is_not_configured():
    assert available("U-DEMO-9", date(2027, 1, 1), date(2027, 1, 2), BOOKINGS) == "not_configured"


def test_overlap_is_unavailable():
    assert available("U-DEMO-1", date(2027, 1, 11), date(2027, 1, 13), BOOKINGS) == "unavailable"


def test_checkout_day_is_free():
    assert available("U-DEMO-1", date(2027, 1, 12), date(2027, 1, 14), BOOKINGS) == "available"
