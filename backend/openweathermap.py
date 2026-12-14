#!/usr/bin/env python
# -*- coding: utf-8 -*-

import time

import requests
from cleep.common import CATEGORIES
from cleep.core import CleepModule

__all__ = ["Openweathermap"]


class Openweathermap(CleepModule):
    """
    OpenWeatherMap application.
    Returns current weather conditions and forecast.

    Note:
        https://openweathermap.org/api
    """

    MODULE_AUTHOR = "Cleep"
    MODULE_VERSION = "2.0.0"
    MODULE_DEPS = []
    MODULE_CATEGORY = CATEGORIES.SERVICE
    MODULE_DESCRIPTION = "Gets weather conditions using OpenWeatherMap service"
    MODULE_LONGDESCRIPTION = (
        "This application gets data from OpenWeatherMap online service and displays it directly on your device "
        "dashboard.<br>OpenWeatherMap allows to get for free current weather condition and 5 days forecast.<br> "
        "This application also broadcasts weather event on all your devices."
    )
    MODULE_TAGS = ["weather", "forecast"]
    MODULE_URLINFO = "https://github.com/CleepDevice/cleepapp-openweathermap"
    MODULE_URLHELP = "https://github.com/CleepDevice/cleepapp-openweathermap/wiki"
    MODULE_URLSITE = "https://openweathermap.org/"
    MODULE_URLBUGS = "https://github.com/CleepDevice/cleepapp-openweathermap/issues"

    MODULE_CONFIG_FILE = "openweathermap.conf"
    DEFAULT_CONFIG = {"apikey": None}

    OWM_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
    OWM_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
    OWM_ICON_URL = "https://openweathermap.org/img/wn/{0}.png"
    OWM_TASK_DELAY = 900
    OWM_PREVENT_FLOOD = 15
    OWM_WEATHER_CODES = {
        200: "Thunderstorm with light rain",
        201: "Thunderstorm with rain",
        202: "Thunderstorm with heavy rain",
        210: "Light thunderstorm",
        211: "Thunderstorm",
        212: "Heavy thunderstorm",
        221: "Ragged thunderstorm",
        230: "Thunderstorm with light drizzle",
        231: "Thunderstorm with drizzle",
        232: "Thunderstorm with heavy drizzle",
        300: "Light intensity drizzle",
        301: "Drizzle",
        302: "Heavy intensity drizzle",
        310: "Light intensity drizzle rain",
        311: "Drizzle rain",
        312: "Heavy intensity drizzle rain",
        313: "Shower rain and drizzle",
        314: "Heavy shower rain and drizzle",
        321: "Shower drizzle",
        500: "Light rain",
        501: "Moderate rain",
        502: "Heavy intensity rain",
        503: "Very heavy rain",
        504: "Extreme rain",
        511: "Freezing rain",
        520: "Light intensity shower rain",
        521: "Shower rain",
        522: "Heavy intensity shower rain",
        531: "Ragged shower rain",
        600: "Light snow",
        601: "Snow",
        602: "Heavy snow",
        611: "Sleet",
        612: "Shower sleet",
        613: "Light rain and snow",
        615: "Light rain and snow",
        616: "Rain and snow",
        620: "Light shower snow",
        621: "Shower snow",
        622: "Heavy shower snow",
        701: "Mist",
        711: "Smoke",
        721: "Haze",
        731: "Sand, dust whirls",
        741: "Fog",
        751: "Sand",
        761: "Dust",
        762: "Volcanic ash",
        771: "Squalls",
        781: "Tornado",
        800: "Clear sky",
        801: "Few clouds",
        802: "Scattered clouds",
        803: "Broken clouds",
        804: "Overcast clouds",
        900: "Tornado",
        901: "Tropical storm",
        902: "Hurricane",
        903: "Cold",
        904: "Hot",
        905: "Windy",
        906: "Hail",
        951: "Calm",
        952: "Light breeze",
        953: "Gentle breeze",
        954: "Moderate breeze",
        955: "Fresh breeze",
        956: "Strong breeze",
        957: "High wind, near gale",
        958: "Gale",
        959: "Severe gale",
        960: "Storm",
        961: "Violent storm",
        962: "Hurricane",
    }
    # 16-point compass (0° = N); index = round(deg / 22.5) % 16
    OWM_WIND_DIRECTIONS = (
        "N",
        "NNE",
        "NE",
        "ENE",
        "E",
        "ESE",
        "SE",
        "SSE",
        "S",
        "SSW",
        "SW",
        "WSW",
        "W",
        "WNW",
        "NW",
        "NNW",
    )

    def __init__(self, bootstrap, debug_enabled):
        """
        Constructor

        Args:
            bootstrap (dict): bootstrap objects
            debug_enabled (bool): flag to set debug level to logger
        """
        # init
        CleepModule.__init__(self, bootstrap, debug_enabled)

        # members
        self.weather_task = None
        self.__owm_uuid = None
        self.__forecast = []
        self.__weather_update_busy = False

        # events
        self.openweathermap_weather_update = self._get_event("openweathermap.weather.update")

    def _configure(self):
        """
        Configure module
        """
        # add openweathermap device
        if self._get_device_count() == 0:
            owm = {
                "type": "openweathermap",
                "name": "OpenWeatherMap",
                "lastupdate": None,
                "celsius": None,
                "fahrenheit": None,
                "humidity": None,
                "pressure": None,
                "windspeed": None,
                "winddirection": None,
                "code": None,
                "condition": None,
                "icon": None,
            }
            self._add_device(owm)

        # get device uuid
        devices = self.get_module_devices()
        self.__owm_uuid = list(devices.keys())[0]

    def _on_start(self):
        """
        Module starts
        """
        # update weather conditions
        self._force_weather_update()

        # start weather task
        self._start_weather_task()

    def _on_stop(self):
        """
        Module stops
        """
        self._stop_weather_task()

    def _force_weather_update(self):
        """
        Force weather update according to last update to not flood owm api
        """
        # get devices if not provided
        devices = self.get_module_devices()

        last_update = devices[self.__owm_uuid].get("lastupdate")
        if last_update is None or last_update + self.OWM_PREVENT_FLOOD < time.time():
            self._weather_task()

    def _start_weather_task(self):
        """
        Start weather task
        """
        if self.weather_task is None:
            self.weather_task = self.task_factory.create_task(
                interval=self.OWM_TASK_DELAY,
                task=self._weather_task,
            )
            self.weather_task.start()

    def _stop_weather_task(self):
        """
        Stop weather task
        """
        if self.weather_task:
            self.weather_task.stop()

    def _restart_weather_task(self):
        """
        Restart weather task
        """
        self._stop_weather_task()
        self._start_weather_task()

    def _owm_request(self, url, params):
        """
        Request OWM api

        Args:
            url (string): request url
            params (dict): dict of parameters

        Returns:
            tuple: request response::

                (
                    status (int): request status code,
                    data (dict): request response data
                )

        """
        status = None
        resp_data = None
        try:
            safe_params = {k: ("***" if k == "appid" else v) for k, v in (params or {}).items()}
            self.logger.debug("OWM request %s params=%s", url, safe_params)
            resp = requests.get(url, params=params, timeout=30.0)
            resp_data = resp.json()
            self.logger.debug("OWM response status=%s", resp.status_code)
            status = resp.status_code
            if status != 200:
                self.logger.error("OWM api response [%s]: %s", status, resp_data)

        except Exception:
            self.logger.exception("Error while requesting OWM API:")

        return (status, resp_data)

    def _get_weather(self, apikey):
        """
        Get weather condition

        Args:
            apikey (string): OWM apikey

        Returns:
            dict: weather conditions (see http://openweathermap.org/current#parameter for output format)

        Raises:
            InvalidParameter: if input parameter is invalid
            CommandError: if command failed
        """
        # check parameter
        self._check_parameters([{"name": "apikey", "value": apikey, "type": str}])

        # get position infos from parameters app
        resp = self.send_command("get_position", "parameters")
        self.logger.debug("Get position from parameters module resp: %s", resp)
        if not resp or resp.error:
            message = resp.error if resp else "No response"
            raise Exception(f"Unable to get device position ({message})")
        position = resp.data

        # request api
        status, resp = self._owm_request(
            self.OWM_WEATHER_URL,
            {
                "appid": apikey,
                "lat": position["latitude"],
                "lon": position["longitude"],
                "units": "metric",
                "mode": "json",
            },
        )
        self.logger.debug("OWM response: %s", resp)

        # handle errors
        if status == 401:
            raise Exception("Invalid OWM api key")
        if status != 200:
            raise Exception(f"Error requesting openweathermap api (status {status})")
        if not isinstance(resp, dict) or "cod" not in resp:
            raise Exception("Invalid OWM api response format. Is API changed?")
        # Weather endpoint returns cod as int; some edge proxies stringify it.
        if int(resp["cod"]) != 200:
            raise Exception(resp["message"] if "message" in resp else "Unknown error from api")

        return resp

    def _get_forecast(self, apikey):
        """
        Get forecast (5 days with 3 hours step)

        Args:
            apikey (string): OWM apikey

        Returns:
            list: forecast entries (see https://openweathermap.org/forecast5)::

                [
                    {
                        main (dict),
                        weather (list),
                        clouds (dict),
                        wind (dict),
                        visibility (int),
                        pop (float),
                        rain (dict),
                        sys (dict),
                    },
                    ...
                ]

        Raises:
            InvalidParameter: if input parameter is invalid
            Exception: if command failed
        """
        # check parameter
        self._check_parameters([{"name": "apikey", "value": apikey, "type": str}])

        # get position infos from parameters app
        resp = self.send_command("get_position", "parameters")
        self.logger.debug("Get position from parameters module resp: %s", resp)
        if not resp or resp.error:
            message = resp.error if resp else "No response"
            raise Exception(f"Unable to get device position ({message})")
        position = resp.data

        # request api
        status, resp = self._owm_request(
            self.OWM_FORECAST_URL,
            {
                "appid": apikey,
                "lat": position["latitude"],
                "lon": position["longitude"],
                "units": "metric",
                "mode": "json",
            },
        )
        self.logger.trace("OWM forecast response: %s", resp)

        # handle errors
        if status == 401:
            raise Exception("Invalid OWM api key")
        if status != 200:
            raise Exception(f"Error requesting openweathermap api (status {status})")
        if not isinstance(resp, dict) or "cod" not in resp:
            raise Exception("Invalid OWM api response format. Is API changed?")
        if resp["cod"] != "200":  # cod is string for forecast request
            message = resp["message"] if "message" in resp else "Unknown error from api"
            raise Exception(f"API message: {message}")
        if "list" not in resp or len(resp["list"]) == 0:
            raise Exception("No forecast data retrieved")

        return resp["list"]

    @staticmethod
    def _wind_direction(degrees):
        """Map wind degrees to a 16-point compass label."""
        try:
            deg = float(degrees) % 360.0
        except (TypeError, ValueError):
            return "N"
        index = int(round(deg / 22.5)) % 16
        return Openweathermap.OWM_WIND_DIRECTIONS[index]

    def _weather_condition_label(self, wid, fallback=None):
        """Human-readable condition; unknown OWM ids do not raise."""
        if wid is None:
            return fallback or "?"
        try:
            code = int(wid)
        except (TypeError, ValueError):
            return fallback or "?"
        return self.OWM_WEATHER_CODES.get(code) or fallback or "?"

    def _weather_task(self):
        """
        Refresh current weather (and best-effort forecast) on the periodic task.
        Emits openweathermap.weather.update with device weather fields.
        """
        if self.__weather_update_busy:
            self.logger.debug("Weather update already running; skip overlapping call")
            return
        self.__weather_update_busy = True
        try:
            self.logger.debug("Update weather conditions")

            config = self._get_config()
            if config["apikey"] is None or len(config["apikey"]) == 0:
                self.logger.debug("No apikey configured")
                return

            weather = self._get_weather(config["apikey"])
            self.logger.debug("Weather keys: %s", list(weather.keys()) if isinstance(weather, dict) else type(weather))

            # Forecast must not block current conditions / device update.
            try:
                self.__forecast = self._get_forecast(config["apikey"])
                self.logger.debug("Forecast entries: %s", len(self.__forecast) if self.__forecast else 0)
            except Exception:
                self.logger.exception("Forecast update failed; keeping previous forecast cache")

            device = self._get_devices()[self.__owm_uuid]
            device["lastupdate"] = int(time.time())
            if "weather" in weather and len(weather["weather"]) > 0:
                entry = weather["weather"][0]
                icon = entry.get("icon")
                device["icon"] = self.OWM_ICON_URL.format(icon or "unknown")
                wid = entry.get("id")
                device["condition"] = self._weather_condition_label(wid, entry.get("description"))
                try:
                    device["code"] = int(wid) if wid is not None else 0
                except (TypeError, ValueError):
                    device["code"] = 0
            else:
                device["icon"] = self.OWM_ICON_URL.format("unknown")
                device["condition"] = "?"
                device["code"] = 0
            if "main" in weather:
                device["celsius"] = weather["main"].get("temp", 0.0)
                device["fahrenheit"] = weather["main"].get("temp", 0.0) * 9.0 / 5.0 + 32.0
                device["pressure"] = weather["main"].get("pressure", 0.0)
                device["humidity"] = weather["main"].get("humidity", 0.0)
            else:
                device["celsius"] = 0.0
                device["fahrenheit"] = 0.0
                device["pressure"] = 0.0
                device["humidity"] = 0.0
            if "wind" in weather:
                device["windspeed"] = weather["wind"].get("speed", 0.0)
                device["winddegrees"] = weather["wind"].get("deg", 0)
                device["winddirection"] = self._wind_direction(weather["wind"].get("deg", 0))
            else:
                device["windspeed"] = 0.0
                device["winddegrees"] = 0.0
                device["winddirection"] = "N"

            self._update_device(self.__owm_uuid, device)

            event_keys = [
                "icon",
                "condition",
                "code",
                "celsius",
                "fahrenheit",
                "pressure",
                "humidity",
                "windspeed",
                "winddegrees",
                "winddirection",
                "lastupdate",
            ]
            self.openweathermap_weather_update.send(
                params={k: v for k, v in device.items() if k in event_keys},
                device_id=self.__owm_uuid,
            )

        except Exception:
            self.logger.exception("Exception during weather task:")
        finally:
            self.__weather_update_busy = False

    def set_apikey(self, apikey):
        """
        Set openweathermap apikey

        Args:
            apikey (string): OWM apikey

        Returns:
            bool: True if apikey saved successfully

        Raises:
            Exception: if weather or forecast probe fails with this key
        """
        self._check_parameters([{"name": "apikey", "value": apikey, "type": str}])

        # Probe both free-plan endpoints before persisting.
        self._get_weather(apikey)
        self._get_forecast(apikey)

        # Persist first so a forced refresh reads the new key.
        saved = self._update_config({"apikey": apikey})
        if not saved:
            raise Exception("Unable to save apikey")

        self._restart_weather_task()
        self._force_weather_update()
        return True

    def get_weather(self):
        """
        Return current weather device fields (dashboard / action scripts).

        Returns:
            dict: openweathermap device data::

                {
                    uuid (str): device uuid,
                    type (str): always "openweathermap",
                    name (str): device display name,
                    lastupdate (int): unix timestamp of last successful weather refresh (or None),
                    celsius (float): temperature in °C (or None),
                    fahrenheit (float): temperature in °F (or None),
                    humidity (float): relative humidity % (or None),
                    pressure (float): pressure in hPa (or None),
                    windspeed (float): wind speed in m/s (or None),
                    winddirection (str): 16-point compass label (or None),
                    winddegrees (float): wind direction in degrees (or None),
                    code (int): OWM weather condition id (or None),
                    condition (str): human-readable condition (or None),
                    icon (str): OWM icon URL (or None),
                }

        """
        return self._get_devices()[self.__owm_uuid]

    def get_forecast(self):
        """
        Return last cached forecast (3-hour steps, up to 5 days).
        May be empty if Cleep just restarted or forecast fetch failed.

        Returns:
            list: forecast entries from OWM free Forecast 5 day / 3 hour API::

                [
                    {
                        dt (int): forecast unix timestamp,
                        main (dict): {
                            temp (float): temperature °C,
                            humidity (float): humidity %,
                            pressure (float): pressure hPa,
                            ...
                        },
                        weather (list): [
                            {
                                id (int): OWM condition id,
                                main (str): condition group,
                                description (str): condition text,
                                icon (str): icon code (e.g. "01d"),
                            },
                            ...
                        ],
                        clouds (dict): cloudiness data,
                        wind (dict): {
                            speed (float): wind speed m/s,
                            deg (float): wind direction degrees,
                        },
                        visibility (int): visibility meters,
                        pop (float): probability of precipitation 0..1,
                        rain (dict): precipitation volume when present,
                        sys (dict): part-of-day metadata,
                        dt_txt (str): forecast time as text,
                    },
                    ...
                ]

        """
        return self.__forecast
