# Changelog

## [2.0.0] - 2026-12-14

### Changed

- Bump to 2.0.0 for Cleep ≥ 0.2.1 delivery
- Add black/isort pre-commit hooks, `.codacy.yml`, richer `.gitignore` (parity with other apps)
- Stay on free-plan **Current Weather + 5 day / 3 hour Forecast** (`api.openweathermap.org/data/2.5/*`); One Call is a separate paid-allowance product — not used
- `set_apikey` probes weather **and** forecast, then persists the key before forcing a refresh
- Wind compass uses a clean 16-point mapping (`round(deg/22.5) % 16`)

### Fixed

- Forecast chart button only when the `charts` app is installed (nvd3 stack)
- Widget temperature binding uses `$ctrl.device`; night icons map to valid weather-icons classes (e.g. clear → `wi-night-clear`)
- Forecast fetch failure no longer blocks current weather / device / event update
- Unknown OWM condition codes fall back to API description (no KeyError)
- Null/invalid OWM JSON responses handled without TypeError
- API key redacted from OWM request debug logs
- Overlapping weather updates skipped (`__weather_update_busy`)
- Forecast dialog tolerates missing `main`/`wind` fields; dialog temp uses `hrTemperature`
- Identified-message emoji `:fogggy:` → `:foggy:`; OWM code 613 mapped
- Remove duplicate unit test / unused `$q` inject

## [1.3.0] - 2024-10-23
### Changed
- Migrate to Cleep components
- Use task_factory

## [1.2.4] - 2023-03-14
### Changed
- Improve code quality (lint+black)

## [1.2.3] - 2022-02-03
### Fixed
- Fix missing D3 library which is no longer part of core

## [1.2.2] - 2021-07-09
### Fixed
* Fix invalid apikey issue
* Fix invalid app urls

## [1.2.1] - 2021-06-11
### Added
* Handle charts app

## [1.2.0] - 2021-06-10
### Changed
* Migrate to python3
* Fix small issues
* Improve code quality
* Improve code confidence

## [1.1.0] - 2021-09-30
### Changed
* Update after core changes

## [1.0.1] - 2019-05-02
### Fixed
* Add missing weather fonts

## [1.0.0] - 2019-05-02
### Added
* First release
