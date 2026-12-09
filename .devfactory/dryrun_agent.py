"""Deterministic stand-in for the agent (validation P2, NO AI call): writes a fixed change in the work tree.

Run as the isolated agent user under the network lock, exactly where the real agent runs.
"""
import json
import os
from pathlib import Path
from datetime import date
import runpy

FIXED = '''"""Fictitious sandbox module (Dev Factory P2 dry run)."""
from datetime import date


def available(unit: str, start: date, end: date, bookings: dict[str, list[tuple[date, date]]]) -> str:
    if unit not in bookings:
        return "not_configured"
    if start >= end:
        raise ValueError("empty stay")
    overlaps = any(b_start < end and start < b_end for b_start, b_end in bookings[unit])
    return "unavailable" if overlaps else "available"
'''
BUGGY = '''from datetime import date

def available(unit, start, end, bookings):
    if unit not in bookings:
        return "not_configured"
    return "available"
'''
ACCEPTANCE = '''from datetime import date
from availability import available

BOOKINGS = {"U-DEMO-1": [(date(2027, 1, 10), date(2027, 1, 12))]}


def test_unknown_unit_is_not_configured():
    assert available("U-DEMO-9", date(2027, 1, 1), date(2027, 1, 2), BOOKINGS) == "not_configured"


def test_overlap_is_unavailable():
    assert available("U-DEMO-1", date(2027, 1, 11), date(2027, 1, 13), BOOKINGS) == "unavailable"


def test_checkout_day_is_free():
    assert available("U-DEMO-1", date(2027, 1, 12), date(2027, 1, 14), BOOKINGS) == "available"
'''


def verdicts():
    # This executes ONLY inside the isolated, unprivileged agent process.
    cases = [("Unité inconnue : non configuré", "U-DEMO-9", 1, 2, "not_configured"),
             ("Chevauchement de réservations : indisponible", "U-DEMO-1", 11, 13, "unavailable"),
             ("Le jour de départ est libre", "U-DEMO-1", 12, 14, "available")]
    try:
        available = runpy.run_path("availability.py")["available"]
    except Exception:
        available = None
    result = []
    for criterion, unit, start, end, expected in cases:
        try:
            actual = available(unit, date(2027, 1, start), date(2027, 1, end),
                               {"U-DEMO-1": [(date(2027, 1, 10), date(2027, 1, 12))]})
            passed = actual == expected
        except Exception:
            passed = False
        result.append({"criterion": criterion, "status": "pass" if passed else "fail"})
    return result

if __name__ == "__main__":
    if os.environ["ROLE"] == "developer":
        with open("availability.py", "w", encoding="utf-8") as f:
            f.write(FIXED if Path("tests/acceptance/test_dry_run.py").is_file() else BUGGY)
    else:
        os.makedirs("tests/acceptance", exist_ok=True)
        with open("tests/acceptance/test_dry_run.py", "w", encoding="utf-8") as f:
            f.write(ACCEPTANCE)
        with open(".devfactory-verdicts.json", "w", encoding="utf-8") as f:
            json.dump(verdicts(), f, ensure_ascii=False)
    print("dry run change written")
