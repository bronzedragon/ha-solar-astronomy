"""Regression checks against NASA GSFC catalog, times in TD/TT, not UTC."""
import importlib.util
import os
from pathlib import Path
import sys
from datetime import datetime, timezone
import pytest

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "solar_astronomy"
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

# Espenak & Meeus, NASA GSFC, SE2001-2100.html.
REFERENCE = [
    ("2027-02-06T16:00:48", "annular", .2952),
    ("2027-08-02T10:07:50", "total", .1421),
    ("2028-01-26T15:08:59", "annular", .3901),
    ("2028-07-22T02:56:40", "total", .6056),
    ("2029-01-14T17:13:48", "partial", 1.0553),
    ("2029-06-12T04:06:13", "partial", 1.2943),
    ("2029-07-11T15:37:19", "partial", 1.4191),
    ("2029-12-05T15:03:58", "partial", 1.0609),
]
@pytest.fixture(scope="module")
def results():
    engine = load("engine").Engine(os.environ.get("SOLAR_EPHEMERIS_DIR", "."))
    eclipse = load("eclipse")
    events = eclipse.global_eclipses(engine, datetime(2027,1,1,tzinfo=timezone.utc), datetime(2030,1,1,tzinfo=timezone.utc))
    return engine, events

def test_event_inventory(results):
    _, events = results
    assert [e.peak.date().isoformat() for e in events] == [r[0][:10] for r in REFERENCE]

@pytest.mark.parametrize("stamp,kind,gamma",REFERENCE)
def test_reference(results,stamp,kind,gamma):
    engine, events = results
    ref = datetime.fromisoformat(stamp)
    expected_tt = engine.ts.tt(ref.year,ref.month,ref.day,ref.hour,ref.minute,ref.second)
    matches = [e for e in events if e.peak.date()==ref.date()]
    assert len(matches)==1
    e = matches[0]
    seconds = abs(engine.ts.from_datetime(e.peak).tt-expected_tt.tt)*86400
    assert seconds <= 120, f"peak error {seconds:.1f} seconds"
    assert e.kind == kind
    assert abs(e.axis_distance_km/6378.137-gamma) <= .01
