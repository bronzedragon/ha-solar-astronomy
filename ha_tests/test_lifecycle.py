"""Exercise HA config entries and entities with deterministic astronomy fixtures."""
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import MockConfigEntry

DOMAIN = "solar_astronomy"
pytestmark = [pytest.mark.asyncio, pytest.mark.usefixtures("enable_custom_integrations")]


async def test_lifecycle(hass):
    from custom_components.solar_astronomy.engine import LABELS

    peak = dt_util.utcnow() + timedelta(days=7)
    annual = [(key, peak) for key in LABELS]
    global_event = SimpleNamespace(peak=peak, kind="total", axis_distance_km=1000)
    local_event = SimpleNamespace(
        peak=peak, kind="partial", global_kind="total", solar_altitude=20.0,
        solar_diameter_deg=0.53, minimum_altitude_deg=1.06,
    )
    entry = MockConfigEntry(domain=DOMAIN, title="Solar Astronomy", data={}, unique_id="home")
    entry.add_to_hass(hass)

    with (
        patch("custom_components.solar_astronomy.Engine") as engine,
        patch("custom_components.solar_astronomy.global_eclipses", return_value=[global_event]),
        patch("custom_components.solar_astronomy.local_eclipses", return_value=[local_event]) as local,
    ):
        engine.return_value.annual.return_value = annual
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.LOADED

        registry = er.async_get(hass)
        entities = er.async_entries_for_config_entry(registry, entry.entry_id)
        assert len([e for e in entities if e.domain == "sensor"]) == 9
        assert len([e for e in entities if e.domain == "calendar"]) == 3

        for entity in entities:
            state = hass.states.get(entity.entity_id)
            assert state is not None
            assert state.state not in ("unknown", "unavailable")

        coordinator = entry.runtime_data
        await coordinator.async_refresh()
        assert coordinator.last_update_success
        assert local.call_count == 1
        hass.config.latitude += 0.1
        await coordinator.async_refresh()
        assert local.call_count == 2

        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.NOT_LOADED


async def test_config_flow(hass):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    with patch("custom_components.solar_astronomy.async_setup_entry", return_value=True):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
        await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Solar Astronomy"
