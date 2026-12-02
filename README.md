# Solar Astronomy 0.1.0 — development prototype

A custom Home Assistant integration that augments the native Sun integration using Skyfield and JPL DE440s.

## Installation

Copy `custom_components/solar_astronomy` into `/config/custom_components/` on Home Assistant, or add this repository to HACS as a custom Integration repository. Restart Core, then add Solar Astronomy under Settings > Devices & services.

First setup downloads DE440s into `/config/solar_astronomy_data`; alternatively place the trusted `de440s.bsp` there beforehand. The integration uses HA latitude, longitude and elevation for local transits. UTC timestamps are displayed in HA's configured timezone.

## Supported events

Eight timestamp sensors: four seasonal events, perihelion, aphelion, solar noon and midnight. Annual events calendar only; marker duration one minute, not physical duration. No sunrise/sunset duplication.

## Development status

Prototype, not production validated. No PyEphem validation, eclipses, custom event bus, twilight or continuous measurements yet. No checksum verification or bounded calendar query cache yet. DE440s has finite coverage (1849–2150 approximately); queries outside coverage are unsupported. Not published in the default HACS catalog. HA and Skyfield runtime tests required before production. Version dependency must be verified against target HA Python environment.

# ha-solar-astronomy
Solar Astronomy
