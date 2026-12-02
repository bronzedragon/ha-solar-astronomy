"""Topocentric solar eclipse visibility using Skyfield WGS84."""
from dataclasses import dataclass
from datetime import datetime, timedelta
import numpy as np
from skyfield.api import wgs84
from skyfield.searchlib import find_minima, find_discrete

HORIZON_CLEARANCE_DIAMETERS = 2.0

def clearance(altitude, solar_radius):
    """Solar centre altitude minus two apparent solar diameters, in degrees."""
    return altitude - HORIZON_CLEARANCE_DIAMETERS * 2 * np.degrees(solar_radius)

@dataclass(frozen=True)
class LocalEclipse:
    peak: datetime
    kind: str
    global_peak: datetime
    global_kind: str
    solar_altitude: float
    solar_diameter_deg: float
    minimum_altitude_deg: float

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
        return (sep-mr)/sr
    def eligible(t):
        sep, sr, mr, alt = geometry(t)
        return (sep < sr+mr) & (clearance(alt, sr) >= 0)
    eligible.step_days = 1/1440
    score.step_days = 1/1440
    result = []
    for event in events:
        center = ts.from_datetime(event.peak)
        start, end = ts.tt_jd(center.tt-0.5), ts.tt_jd(center.tt+0.5)
        # Partition into observable intervals; include threshold boundaries
        # so a sunrise eclipse reaching clearance after maximum is retained.
        transitions, states = find_discrete(start, end, eligible)
        intervals = []
        left = start if bool(eligible(start)) else None
        for t, state in zip(transitions, states):
            if state:
                left = t
            elif left is not None:
                intervals.append((left, t))
                left = None
        if left is not None:
            intervals.append((left, end))
        candidates = []
        for a, b in intervals:
            if b.tt <= a.tt:
                continue
            # Move a small distance inside each interval to avoid root rounding.
            margin = min(0.25/86400, (b.tt-a.tt)/4)
            lo, hi = ts.tt_jd(a.tt+margin), ts.tt_jd(b.tt-margin)
            times, _ = find_minima(lo, hi, score)
            for t in [lo, *times, hi]:
                sep, sr, mr, alt = map(float, geometry(t))
                if sep >= sr+mr or clearance(alt, sr) < 0:
                    continue
                kind = "total" if mr >= sep+sr else "annular" if sr >= sep+mr else "partial"
                diameter = float(2*np.degrees(sr))
                candidates.append(((sep-mr)/sr, LocalEclipse(t.utc_datetime(),kind,event.peak,event.kind,alt,diameter,HORIZON_CLEARANCE_DIAMETERS*diameter)))
        if candidates:
            result.append(min(candidates,key=lambda x:x[0])[1])
    return sorted(result,key=lambda e:e.peak)
