# Openweathermap [![Coverage Status](https://coveralls.io/repos/github/CleepDevice/cleepapp-openweathermap/badge.svg)](https://coveralls.io/github/CleepDevice/cleepapp-openweathermap) [![Codacy Badge](https://app.codacy.com/project/badge/Grade/1faa2d98b7854d1683d742dcbc4790a0)](https://www.codacy.com/gh/CleepDevice/cleepapp-openweathermap/dashboard?utm_source=github.com&amp;utm_medium=referral&amp;utm_content=CleepDevice/cleepapp-openweathermap&amp;utm_campaign=Badge_Grade)

This application connects to OpenWeatherMap online service to retrieve current weather conditions around your device.

Data is refreshed automatically every 15 minutes.

Requires Cleep ≥ 0.2.1. Forecast charts need the **charts** app (nvd3 stack).

Uses OpenWeatherMap **free** Current Weather + 5‑day / 3‑hour Forecast APIs (`/data/2.5/weather` and `/data/2.5/forecast`). One Call API is not used (separate subscription / daily paid allowance).

It adds a new widget on your device dashboard:

![Dashboard widget](https://raw.githubusercontent.com/CleepDevice/cleepapp-openweathermap/master/resources/dashboard.jpg)

## Charts

If charts application is installed, it can display forecast for next 5 days (temperature, humidity, pressure and wind)

![Forecast dialog](https://raw.githubusercontent.com/CleepDevice/cleepapp-openweathermap/master/resources/forecast.jpg)

## Configuration

Go to https://openweathermap.org/ official website and create a free account. Then set your apikey in openweathermap config page on your device.

Now your device is able to broadcast weather event to all your devices
