"""Topocentric solar eclipse visibility using Skyfield WGS84."""
from dataclasses import dataclass
from datetime import datetime, timedelta
import numpy as np
from skyfield.api import wgs84
from skyfield.searchlib import find_minima

@dataclass(frozen=True)
class LocalEclipse:
    peak: datetime
    kind: str
    global_peak: datetime
    global_kind: str
    solar_altitude: float

def local_eclipses(engine, events, latitude, longitude, elevation):
    """Find visible local maxima. Geometric horizon; no terrain or refraction."""
    observer = engine.eph["earth"] + wgs84.latlon(latitude, longitude, elevation_m=elevation)
    sun, moon = engine.eph["sun"], engine.eph["moon"]
    ts = engine.ts
    def geometry(t):
        o = observer.at(t)
        s = o.observe(sun).apparent()
        m = o.observe(moon).apparent()
        sep = s.separation_from(m).radians
        sr = np.arcsin(695700.0 / s.distance().km)
        mr = np.arcsin(1737.4 / m.distance().km)
        altitude = s.altaz()[0].degrees
        return sep, sr, mr, altitude
    def score(t):
        sep, sr, mr, alt = geometry(t)
        # Minimize normalized disk separation subject to upper limb above horizon.
        return (sep-mr)/sr + np.maximum(0, -(alt+np.degrees(sr)))*1000
    score.step_days = 1/1440
    result = []
    for event in events:
        center = ts.from_datetime(event.peak)
        start, end = ts.tt_jd(center.tt-0.5), ts.tt_jd(center.tt+0.5)
        times, _ = find_minima(start, end, score)
        candidates = []
        for t in times:
            sep, sr, mr, alt = map(float, geometry(t))
            if sep >= sr+mr or alt+np.degrees(sr) <= 0:
                continue
            kind = "total" if mr >= sep+sr else "annular" if sr >= sep+mr else "partial"
            candidates.append(((sep-mr)/sr, LocalEclipse(t.utc_datetime(),kind,event.peak,event.kind,alt)))
        if candidates:
            result.append(min(candidates,key=lambda x:x[0])[1])
    return sorted(result,key=lambda e:e.peak)
