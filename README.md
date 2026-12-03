<p align="center"><img src="custom_components/solar_astronomy/brand/icon@2x.png" width="128" alt="Solar Astronomy brand icon"></p>

# Solar Astronomy

A custom Home Assistant integration that augments the native Sun integration using Skyfield and JPL DE440s.

## Installation

Copy `custom_components/solar_astronomy` into `/config/custom_components/` on Home Assistant, or add this repository to HACS as a custom Integration repository. Restart Core, then add Solar Astronomy under Settings > Devices & services.

First setup downloads DE440s into `/config/solar_astronomy_data`; alternatively place the trusted `de440s.bsp` there beforehand. Annual events are geocentric; local eclipse calculations use HA latitude, longitude and elevation. UTC timestamps are displayed in HA's configured timezone.

## Supported events

Six timestamp sensors: four seasonal events, perihelion and aphelion. Solar noon and midnight sensors are removed. Annual events calendar; marker duration one minute, not physical duration. No sunrise/sunset duplication.

## Scope and limitations

Designed for informational notices, including displays up to 14 days before an event. Feature development is complete at v0.2.3; release validation and maintenance continue. Scientific contact times, obscuration, observation planning and independent PyEphem verification are outside scope. DE440s has finite coverage (approximately 1849–2150). Not yet listed in the default HACS catalog. Local predictions are approximate; never use this integration to determine safe solar viewing conditions.

## Experimental global eclipses
DE440s new-moon searches minimize apparent shadow-axis distance. Spherical Earth and fixed solar/lunar radii approximate shadow intersection; hybrid candidates and uncertain grazing cases are not definitive classifications. Next global eclipse timestamp and a separate global calendar are exposed. Local visibility is approximate; scientific contact times are outside scope. Validate against NASA GSFC eclipse catalogs before automation use: https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html

## Local solar eclipses (experimental)
WGS84 topocentric apparent Sun/Moon disks determine local partial, total or annular visibility. Uses HA latitude, longitude and elevation, refreshes on location change and every 30 days, with a ten-year rolling search. Local timestamp and type sensors plus a separate local calendar are provided. Local eclipses must reach a geometric solar-centre altitude of at least two apparent solar diameters (typically about 1.0–1.1 degrees) while disks overlap. The threshold varies with the calculated solar angular size. Eclipses starting below the threshold qualify only if they later reach it before eclipse end. The local timestamp is the approximate best observable magnitude within this interval. No terrain, refraction, weather or contact times. Very short eligible intervals may be missed by the one-minute search sampling. No matching eclipse within the search window yields unknown.

## 14-day notice example

Use a template binary sensor or your display scheduler. This example evaluates the next local eclipse timestamp, with a rolling 14-day window ending at the predicted event:

```yaml
template:
  - binary_sensor:
      - name: Solar Eclipse Notice
        state: >-
          {% set event = as_timestamp(states('sensor.solar_astronomy_next_local_solar_eclipse'), none) %}
          {{ event is not none and 0 <= event - as_timestamp(now()) <= 14 * 86400 }}
```

Adjust the entity ID if renamed. Use the same pattern for annual events. The notice window belongs to the display scheduler, not the astronomy calculation engine.

## Maintenance and release

HACS, Hassfest, astronomy regression tests, HA lifecycle tests, lint and CodeQL run on pushes. Dependency review runs on pull requests. The HA baseline is a test target, not a declared minimum until validated. Beta tests are advisory. Release publication is manual: run Publish release on main with the exact manifest version after all required push workflows pass for that commit. No automatic release or version bump occurs.
