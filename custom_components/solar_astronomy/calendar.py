from datetime import timedelta
from homeassistant.components.calendar import CalendarEntity,CalendarEvent
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util
from .engine import LABELS
from .eclipse import global_eclipses
from .local_eclipse import local_eclipses

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([SolarCalendar(entry.runtime_data),EclipseCalendar(entry.runtime_data),LocalEclipseCalendar(entry.runtime_data)])

class SolarCalendar(CoordinatorEntity,CalendarEntity):
    _attr_name='Solar Astronomy Events'
    _attr_unique_id='solar_astronomy_events'
    def _event(self,key,t):
        return CalendarEvent(start=t,end=t+timedelta(minutes=1),summary=LABELS[key],description=f'event_type={key}; engine=skyfield; duration is a calendar marker')
    @property
    def event(self):
        now=dt_util.utcnow()
        return next((self._event(k,t) for k,t in self.coordinator.data if t+timedelta(minutes=1)>now),None)
    async def async_get_events(self,hass,start_date,end_date):
        events=await hass.async_add_executor_job(self.coordinator.engine.annual,start_date-timedelta(minutes=1),end_date)
        return [self._event(k,t) for k,t in events if t<end_date and t+timedelta(minutes=1)>start_date]

class EclipseCalendar(CoordinatorEntity,CalendarEntity):
    _attr_name='Solar Eclipses Global'
    _attr_unique_id='solar_astronomy_global_eclipses'
    def _event(self,e):
        return CalendarEvent(start=e.peak,end=e.peak+timedelta(minutes=1),summary=f'Solar eclipse ({e.kind})',description='Global approximate greatest eclipse; local visibility not calculated; one-minute marker.')
    @property
    def event(self):
        now=dt_util.utcnow()
        return next((self._event(e) for e in self.coordinator.eclipse_cache if e.peak+timedelta(minutes=1)>now),None)
    async def async_get_events(self,hass,start_date,end_date):
        events=await hass.async_add_executor_job(global_eclipses,self.coordinator.engine,start_date-timedelta(minutes=1),end_date)
        return [self._event(e) for e in events if e.peak<end_date and e.peak+timedelta(minutes=1)>start_date]

class LocalEclipseCalendar(CoordinatorEntity,CalendarEntity):
    _attr_name='Solar Eclipses Local'
    _attr_unique_id='solar_astronomy_local_eclipses'
    def _event(self,e):
        return CalendarEvent(start=e.peak,end=e.peak+timedelta(minutes=1),summary=f'Local solar eclipse ({e.kind})',description=f'Approximate maximum within two-diameter horizon clearance; geometric solar altitude {e.solar_altitude:.2f} degrees; one-minute marker, not duration.')
    @property
    def event(self):
        now=dt_util.utcnow()
        return next((self._event(e) for e in self.coordinator.local_cache if e.peak+timedelta(minutes=1)>now),None)
    async def async_get_events(self,hass,start_date,end_date):
        cfg=hass.config
        engine=self.coordinator.engine
        events=await hass.async_add_executor_job(global_eclipses,engine,start_date-timedelta(days=1),end_date+timedelta(days=1))
        local=await hass.async_add_executor_job(local_eclipses,engine,events,cfg.latitude,cfg.longitude,cfg.elevation)
        return [self._event(e) for e in local if e.peak<end_date and e.peak+timedelta(minutes=1)>start_date]
