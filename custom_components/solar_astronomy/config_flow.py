from homeassistant import config_entries

class SolarAstronomyConfigFlow(config_entries.ConfigFlow, domain="solar_astronomy"):
    VERSION = 1
    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id("home")
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Solar Astronomy", data={})
        return self.async_show_form(step_id="user")
