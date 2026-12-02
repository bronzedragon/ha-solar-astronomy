"""UTC astronomical calculations; no Home Assistant dependencies."""
from skyfield import almanac
from skyfield.api import Loader, wgs84
from skyfield.searchlib import find_minima, find_maxima

SEASONS = ('march_equinox', 'june_solstice', 'september_equinox', 'december_solstice')
LABELS = {k:k.replace('_',' ').title() for k in (*SEASONS, 'perihelion','aphelion','solar_noon','solar_midnight')}

class Engine:
    def __init__(self, directory):
        loader = Loader(directory, verbose=False)
        self.ts = loader.timescale(builtin=True)
        self.eph = loader('de440s.bsp')

    def annual(self, start, end):
        t0, t1 = self.ts.from_datetime(start), self.ts.from_datetime(end)
        times, codes = almanac.find_discrete(t0,t1,almanac.seasons(self.eph))
        events = [(SEASONS[int(c)], t.utc_datetime()) for t,c in zip(times,codes)]
        def distance(t):
            return (self.eph['earth']-self.eph['sun']).at(t).distance().au
        distance.step_days = 5.0
        for key, search in [('perihelion',find_minima),('aphelion',find_maxima)]:
            times, _ = search(t0,t1,distance)
            events.extend((key,t.utc_datetime()) for t in times)
        return sorted(events,key=lambda x:x[1])

    def local(self,start,end,latitude,longitude,elevation):
        site = wgs84.latlon(latitude,longitude,elevation_m=elevation)
        t0,t1 = self.ts.from_datetime(start),self.ts.from_datetime(end)
        times,codes = almanac.find_discrete(t0,t1,almanac.meridian_transits(self.eph,self.eph['sun'],site))
        return [('solar_noon' if c else 'solar_midnight',t.utc_datetime()) for t,c in zip(times,codes)]
