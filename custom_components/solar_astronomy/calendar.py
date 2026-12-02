from datetime import timedelta
from homeassistant.components.calendar import CalendarEntity,CalendarEvent
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util
from .engine import LABELS

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([SolarCalendar(entry.runtime_data)])

class SolarCalendar(CoordinatorEntity,CalendarEntity):
    _attr_name='Solar Astronomy Events'
    _attr_unique_id='solar_astronomy_events'
    def _event(self,key,t):
        return CalendarEvent(start=t,end=t+timedelta(minutes=1),summary=LABELS[key],description=f'event_type={key}; engine=skyfield; duration is a calendar marker')
    @property
    def event(self):
        now=dt_util.utcnow()
        return next((self._event(k,t) for k,t in self.coordinator.data if k not in ('solar_noon','solar_midnight') and t+timedelta(minutes=1)>now),None)
    async def async_get_events(self,hass,start_date,end_date):
        events=await hass.async_add_executor_job(self.coordinator.engine.annual,start_date-timedelta(minutes=1),end_date)
        return [self._event(k,t) for k,t in events if t<end_date and t+timedelta(minutes=1)>start_date]
