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
    async_add_entities([SolarSensor(entry.runtime_data,key) for key in LABELS]+[EclipseSensor(entry.runtime_data),LocalEclipseSensor(entry.runtime_data),LocalEclipseTypeSensor(entry.runtime_data)])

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

class EclipseSensor(CoordinatorEntity,SensorEntity):
    _attr_name='Solar Astronomy Next Solar Eclipse'
    _attr_unique_id='solar_astronomy_next_solar_eclipse'
    _attr_device_class=SensorDeviceClass.TIMESTAMP
    @property
    def upcoming(self):
        now=dt_util.utcnow()
        return next((e for e in self.coordinator.eclipse_cache if e.peak>now),None)
    @property
    def native_value(self):
        event=self.upcoming
        return event.peak if event else None
    @property
    def extra_state_attributes(self):
        event=self.upcoming
        return {'scope':'global','engine':'skyfield_de440s_spherical','experimental':True,'eclipse_type':event.kind if event else None,'axis_distance_km':event.axis_distance_km if event else None}

class LocalEclipseSensor(CoordinatorEntity,SensorEntity):
    _attr_name='Solar Astronomy Next Local Solar Eclipse'
    _attr_unique_id='solar_astronomy_next_local_solar_eclipse'
    _attr_device_class=SensorDeviceClass.TIMESTAMP
    @property
    def upcoming(self):
        now=dt_util.utcnow()
        return next((e for e in self.coordinator.local_cache if e.peak>now),None)
    @property
    def native_value(self):
        event=self.upcoming
        return event.peak if event else None
    @property
    def extra_state_attributes(self):
        event=self.upcoming
        return {'scope':'local','engine':'skyfield_de440s_wgs84','experimental':True,'search_horizon_years':10,'eclipse_type':event.kind if event else None,'global_type':event.global_kind if event else None,'solar_altitude':event.solar_altitude if event else None,'horizon_model':'geometric_solar_centre','horizon_clearance_solar_diameters':2.0,'solar_diameter_deg':event.solar_diameter_deg if event else None,'minimum_solar_altitude_deg':event.minimum_altitude_deg if event else None}

class LocalEclipseTypeSensor(LocalEclipseSensor):
    _attr_name='Solar Astronomy Next Local Solar Eclipse Type'
    _attr_unique_id='solar_astronomy_next_local_solar_eclipse_type'
    _attr_device_class=SensorDeviceClass.ENUM
    _attr_options=['partial','annular','total']
    @property
    def native_value(self):
        event=self.upcoming
        return event.kind if event else None
