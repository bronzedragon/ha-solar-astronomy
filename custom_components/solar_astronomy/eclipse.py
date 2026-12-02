"""Experimental spherical shadow-cone global eclipse search using DE440s."""
from dataclasses import dataclass
from datetime import datetime, timedelta
import numpy as np
from skyfield import almanac
from skyfield.searchlib import find_minima

EARTH = 6378.137
MOON = 1737.4
SUN = 695700.0

@dataclass(frozen=True)
class Eclipse:
    peak: datetime
    kind: str
    axis_distance_km: float

def global_eclipses(engine, start, end):
    """Return approximate global maxima, not local visibility predictions."""
    ts, eph = engine.ts, engine.eph
    earth = eph['earth']
    def geometry(t):
        s = earth.at(t).observe(eph['sun']).apparent().position.km
        m = earth.at(t).observe(eph['moon']).apparent().position.km
        v = m-s
        distance = np.linalg.norm(v, axis=0)
        u = v/distance
        z = -np.sum(m*u,axis=0)
        d = np.linalg.norm(m+u*z,axis=0)
        return d,z,distance
    def axis(t):
        return geometry(t)[0]
    axis.step_days = 0.05
    phases, codes = almanac.find_discrete(ts.from_datetime(start-timedelta(days=2)),ts.from_datetime(end+timedelta(days=2)),almanac.moon_phases(eph))
    result = []
    for t,code in zip(phases,codes):
        if int(code)!=0:
            continue
        times,_ = find_minima(ts.tt_jd(t.tt-1),ts.tt_jd(t.tt+1),axis)
        for peak in times:
            dt = peak.utc_datetime()
            if not start <= dt < end:
                continue
            d,z,L = map(float,geometry(peak))
            if z <= 0:
                continue
            pen = MOON+z*(SUN+MOON)/L
            if d > EARTH+pen:
                continue
            slope = (SUN-MOON)/L
            core = MOON-z*slope
            # Spherical approximation: flag grazing and possible hybrid
            # configurations as uncertain rather than claim precise classification.
            if d >= EARTH:
                kind = 'partial' if d > EARTH+abs(core)+EARTH*slope else 'uncertain'
            else:
                near = core+np.sqrt(EARTH**2-d**2)*slope
                kind = 'annular' if near < 0 else ('hybrid_candidate' if core < 0 else 'total')
            result.append(Eclipse(dt,kind,d))
    return sorted(result,key=lambda e:e.peak)
