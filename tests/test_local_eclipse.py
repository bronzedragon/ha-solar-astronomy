"""Local eclipse regression: 2024 April 8 path of totality and controls."""
from datetime import datetime, timezone
import os
import pytest
from test_eclipse_catalog import load

@pytest.fixture(scope="module")
def setup():
    engine = load("engine").Engine(os.environ.get("SOLAR_EPHEMERIS_DIR", "."))
    eclipse = load("eclipse")
    local = load("local_eclipse")
    start = datetime(2024,4,7,tzinfo=timezone.utc)
    end = datetime(2024,4,10,tzinfo=timezone.utc)
    return engine, local, eclipse.global_eclipses(engine,start,end)

@pytest.mark.parametrize("lat,lon,expected",[
    (32.7767,-96.7970,"total"), # Dallas
    (40.7128,-74.0060,"partial"), # New York City
    (-33.8688,151.2093,None), # Sydney
])
def test_visibility(setup,lat,lon,expected):
    engine,local,events=setup
    assert len(events)==1
    found=local.local_eclipses(engine,events,lat,lon,0)
    if expected is None:
        assert found==[]
    else:
        assert len(found)==1
        assert found[0].kind==expected
        assert found[0].peak.date().isoformat()=="2024-04-08"
        assert found[0].solar_altitude>0
