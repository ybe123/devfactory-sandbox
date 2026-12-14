from datetime import date

def available(unit, start, end, bookings):
    if unit not in bookings:
        return "not_configured"
    return "available"
