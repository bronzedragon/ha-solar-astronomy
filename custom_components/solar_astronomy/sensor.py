from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util
from .engine import LABELS

async def async_setup_entry(hass,entry,async_add_entities):
    from homeassistant.helpers import entity_registry as er
    registry = er.async_get(hass)
    for key in ("solar_noon", "solar_midnight"):
        entity_id = registry.async_get_entity_id("sensor", "solar_astronomy", f"solar_astronomy_{key}")
        if entity_id and registry.async_get(entity_id).config_entry_id == entry.entry_id:
            registry.async_remove(entity_id)
    async_add_entities([SolarSensor(entry.runtime_data,key) for key in LABELS])

class SolarSensor(CoordinatorEntity,SensorEntity):
    _attr_device_class=SensorDeviceClass.TIMESTAMP
    def __init__(self,coordinator,key):
        super().__init__(coordinator)
        self.key=key
        self._attr_unique_id=f'solar_astronomy_{key}'
        self._attr_name=f'Solar Astronomy Next {LABELS[key]}'
    @property
    def native_value(self):
        now=dt_util.utcnow()
        return next((t for k,t in self.coordinator.data if k==self.key and t>now),None)
