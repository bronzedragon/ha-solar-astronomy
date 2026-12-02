from datetime import timedelta
from pathlib import Path
from homeassistant.const import Platform
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util
import logging
from .engine import Engine
from .eclipse import global_eclipses

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.CALENDAR]

class SolarCoordinator(DataUpdateCoordinator):
    def __init__(self,hass,entry,engine):
        super().__init__(hass,_LOGGER,name="Solar Astronomy",config_entry=entry,update_interval=timedelta(minutes=1))
        self.engine=engine
        self.annual_cache=[]
        self.annual_day=None
        self.eclipse_cache=[]

    async def _async_update_data(self):
        now=dt_util.utcnow()
        if self.annual_day != now.date():
            self.annual_cache=await self.hass.async_add_executor_job(self.engine.annual,now-timedelta(days=2),now+timedelta(days=400))
            self.eclipse_cache=await self.hass.async_add_executor_job(global_eclipses,self.engine,now-timedelta(days=2),now+timedelta(days=800))
            self.annual_day=now.date()
        return self.annual_cache

async def async_setup_entry(hass,entry):
    from homeassistant.exceptions import ConfigEntryNotReady
    directory=hass.config.path('solar_astronomy_data')
    def initialize():
        Path(directory).mkdir(parents=True,exist_ok=True)
        return Engine(directory)
    try:
        engine=await hass.async_add_executor_job(initialize)
    except Exception as err:
        raise ConfigEntryNotReady(f'Unable to initialize ephemeris: {err}') from err
    coordinator=SolarCoordinator(hass,entry,engine)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data=coordinator
    await hass.config_entries.async_forward_entry_setups(entry,PLATFORMS)
    return True

async def async_unload_entry(hass,entry):
    return await hass.config_entries.async_unload_platforms(entry,PLATFORMS)
