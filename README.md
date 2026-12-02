<p align="center"><img src="custom_components/solar_astronomy/brand/icon@2x.png" width="128" alt="Solar Astronomy brand icon"></p>

# Solar Astronomy 0.2.2 — development prototype

A custom Home Assistant integration that augments the native Sun integration using Skyfield and JPL DE440s.

## Installation

Copy `custom_components/solar_astronomy` into `/config/custom_components/` on Home Assistant, or add this repository to HACS as a custom Integration repository. Restart Core, then add Solar Astronomy under Settings > Devices & services.

First setup downloads DE440s into `/config/solar_astronomy_data`; alternatively place the trusted `de440s.bsp` there beforehand. Annual events are geocentric; local eclipse calculations use HA latitude, longitude and elevation. UTC timestamps are displayed in HA's configured timezone.

## Supported events

Six timestamp sensors: four seasonal events, perihelion and aphelion. Solar noon and midnight sensors are removed. Annual events calendar only; marker duration one minute, not physical duration. No sunrise/sunset duplication.

## Development status

Prototype, not production validated. Solar eclipses are the next priority: global classification and local visibility/contact times. PyEphem verification is planned. Daily solar measurements, twilight and transit sensors are out of scope. No checksum verification or bounded calendar query cache yet. DE440s has finite coverage (1849–2150 approximately); queries outside coverage are unsupported. Not published in the default HACS catalog. HA and Skyfield runtime tests required before production. Version dependency must be verified against target HA Python environment.

# ha-solar-astronomy
Solar Astronomy

## Experimental global eclipses
DE440s new-moon searches minimize apparent shadow-axis distance. Spherical Earth and fixed solar/lunar radii approximate shadow intersection; hybrid candidates and uncertain grazing cases are not definitive classifications. Next global eclipse timestamp and a separate global calendar are exposed. Local visibility is experimental; contact times and production accuracy validation remain pending. Validate against NASA GSFC eclipse catalogs before automation use: https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html

## Local solar eclipses (experimental)
WGS84 topocentric apparent Sun/Moon disks determine local partial, total or annular visibility. Uses HA latitude, longitude and elevation, refreshes on location change and every 30 days, with a ten-year rolling search. Local timestamp and type sensors plus a separate local calendar are provided. Geometric upper-limb horizon only: no terrain, refraction, weather or contact times. Horizon-grazing predictions and magnitude maxima need further validation. No matching eclipse within the search window yields unknown.
