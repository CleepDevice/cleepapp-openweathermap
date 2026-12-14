/**
 * Openweather widget directive
 * Display openweathermap dashboard widget
 * @see owm=>weather-icons associations from https://gist.github.com/tbranyen/62d974681dea8ee0caa1
 */
angular
.module('Cleep')
.directive('openweathermapWidget', ['$mdDialog', 'openweathermapService', 'cleepService', 'toastService',
function($mdDialog, openweathermapService, cleepService, toast) {

    var widgetOpenweathermapController = ['$scope', function($scope) {
        var self = this;
        self.device = $scope.device;
        self.hasCharts = cleepService.isAppInstalled('charts');
        self.loading = true;
        self.selection = 'Temperature';
        self.unit = null;
        self.windData = [];
        self.humidityData = [];
        self.temperatureData = [];
        self.pressureData = [];
        self.forecastData = [];
        // Day-oriented weather-icons names (wi-day-* / wi-*).
        self.icons = {
            200: 'storm-showers',
            201: 'storm-showers',
            202: 'storm-showers',
            210: 'storm-showers',
            211: 'thunderstorm',
            212: 'thunderstorm',
            221: 'thunderstorm',
            230: 'storm-showers',
            231: 'storm-showers',
            232: 'storm-showers',
            300: 'sprinkle',
            301: 'sprinkle',
            302: 'sprinkle',
            310: 'sprinkle',
            311: 'sprinkle',
            312: 'sprinkle',
            313: 'sprinkle',
            314: 'sprinkle',
            321: 'sprinkle',
            500: 'rain',
            501: 'rain',
            502: 'rain',
            503: 'rain',
            504: 'rain',
            511: 'rain-mix',
            520: 'showers',
            521: 'showers',
            522: 'showers',
            531: 'showers',
            600: 'snow',
            601: 'snow',
            602: 'snow',
            611: 'sleet',
            612: 'sleet',
            613: 'rain-mix',
            615: 'rain-mix',
            616: 'rain-mix',
            620: 'rain-mix',
            621: 'rain-mix',
            622: 'rain-mix',
            701: 'sprinkle',
            711: 'smoke',
            721: 'day-haze',
            731: 'cloudy-gusts',
            741: 'fog',
            751: 'cloudy-gusts',
            761: 'dust',
            762: 'smog',
            771: 'day-windy',
            781: 'tornado',
            800: 'sunny',
            801: 'cloudy',
            802: 'cloudy',
            803: 'cloudy',
            804: 'cloudy',
            900: 'tornado',
            901: 'hurricane',
            902: 'hurricane',
            903: 'snowflake-cold',
            904: 'hot',
            905: 'windy',
            906: 'hail',
            951: 'sunny',
            952: 'cloudy-gusts',
            953: 'cloudy-gusts',
            954: 'cloudy-gusts',
            955: 'cloudy-gusts',
            956: 'cloudy-gusts',
            957: 'cloudy-gusts',
            958: 'cloudy-gusts',
            959: 'cloudy-gusts',
            960: 'thunderstorm',
            961: 'thunderstorm',
            962: 'cloudy-gusts'
        };
        // Names that are invalid as wi-night-* — map to real night/neutral classes.
        self.nightIconOverrides = {
            sunny: 'night-clear',
            'day-haze': 'fog',
            'day-windy': 'strong-wind',
            hurricane: 'thunderstorm',
            hot: 'thermometer',
            'snowflake-cold': 'snow',
            smoke: 'fog',
            dust: 'fog',
            smog: 'fog',
            hail: 'rain-mix',
        };
        self.customTimeFormat = [];
        self.graphOptions = {
            chart: {
                type: 'stackedAreaChart',
                height: 200,
                margin : {
                    top: 20,
                    right: 20,
                    bottom: 30,
                    left: 60
                },
                x: function(d){return d && d[0] || 0;},
                y: function(d){return d && d[1] || 0;},
                useVoronoi: false,
                clipEdge: true,
                duration: 500,
                useInteractiveGuideline: true,
                xAxis: {
                    showMaxMin: false,
                    tickFormat: function(d) {
                        return self.customTimeFormat(moment(d,'X').toDate());
                    }
                },
                yAxis: {
                    axisLabel: '',
                    axisLabelDistance: -15,
                },
                showControls: false,
                showLegend: false
            },
            title: {
                enable: false,
                text: ''
            }
        };


        /**
         * Return weather-icons icon class for current device conditions
         */
        self.getIconClass = function() {
            var base = self.icons[self.device.code];
            if( !base ) {
                return 'wi wi-na';
            }
            var icon = self.device.icon || '';
            if( icon.endsWith('d.png') ) {
                return 'wi wi-day-' + base;
            }
            if( icon.endsWith('n.png') ) {
                var night = self.nightIconOverrides[base] || ('night-' + base);
                return 'wi wi-' + night;
            }
            return 'wi wi-' + base;
        };

        /**
         * Cancel dialog
         */
        self.cancelDialog = function() {
            $mdDialog.cancel();
        };

        /**
         * Load forecast when opening dialog
         */
        self.loadDialogData = function() {
            openweathermapService.getForecast()
                .then(function(forecast) {
                    self.windData.splice(0, self.windData.length);
                    self.temperatureData.splice(0, self.temperatureData.length);
                    self.pressureData.splice(0, self.pressureData.length);
                    self.humidityData.splice(0, self.humidityData.length);

                    var rows = (forecast && forecast.data) || [];
                    for( var i=0; i<rows.length; i++ ) {
                        var row = rows[i] || {};
                        var ts = row.dt;
                        var main = row.main || {};
                        var wind = row.wind || {};
                        if( ts == null ) {
                            continue;
                        }
                        self.windData.push([ts, wind.speed != null ? wind.speed : 0]);
                        self.humidityData.push([ts, main.humidity != null ? main.humidity : 0]);
                        self.pressureData.push([ts, main.pressure != null ? main.pressure : 0]);
                        self.temperatureData.push([ts, main.temp != null ? main.temp : 0]);
                    }

                    self.change(null);
                    self.loading = false;
                })
                .catch(function() {
                    // RPC already toasts the command error
                    self.loading = false;
                });
        };

        /**
         * Change type of charts
         */
        self.change = function(type) {
            if( self.selection!==type ) {
                self.forecastData.splice(0, self.forecastData.length);
                if (type === 'humidity') {
                    self.unit = '%';
                    self.graphOptions.chart.color = ['#3F51B5'];
                    self.graphOptions.chart.yAxis.axisLabel = self.unit;
                    self.forecastData.push({
                        key: 'Humidity',
                        values: self.humidityData
                    });
                    self.selection = 'Humidity';
                } else if (type === 'pressure') {
                    self.unit = 'hPa';
                    self.graphOptions.chart.color = ['#CDDC39'];
                    self.graphOptions.chart.yAxis.axisLabel = self.unit;
                    self.forecastData.push({
                        key: 'Pressure',
                        values: self.pressureData
                    });
                    self.selection = 'Pressure';
                } else if (type === 'wind') {
                    self.unit = 'm/s';
                    self.graphOptions.chart.color = ['#03A9F4'];
                    self.graphOptions.chart.yAxis.axisLabel = self.unit;
                    self.forecastData.push({
                        key: 'Wind',
                        values: self.windData
                    });
                    self.selection = 'Wind';
                } else {
                    self.unit = '°C';
                    self.graphOptions.chart.color = ['#FF9800'];
                    self.graphOptions.chart.yAxis.axisLabel = self.unit;
                    self.forecastData.push({
                        key: 'Temperature',
                        values: self.temperatureData
                    });
                    self.selection = 'Temperature';
                }
            }
        };

        /**
         * Open dialog
         */
        self.openDialog = function() {
            if( !self.hasCharts || typeof d3 === 'undefined' ) {
                toast.error('Install the charts app to view forecast graphs');
                return;
            }
            self.loading = true;
            self.forecastData.splice(0, self.forecastData.length);

            self.customTimeFormat = d3.time.format.multi([
                ["%a %H:%M", function(d) { return d.getMinutes(); }],
                ["%a %H:%M", function() { return true; }]
            ]);

            $mdDialog.show({
                controller: function() { return self; },
                controllerAs: '$ctrl',
                templateUrl: 'openweathermap.dialog.html',
                parent: angular.element(document.body),
                clickOutsideToClose: true,
                onComplete: self.loadDialogData,
                onRemoving: () => {
                    var tooltips = $("div[id^='nvtooltip']");
                    for( var i=0; i<tooltips.length; i++ ) {
                        tooltips[i].remove();
                    }
                    self.forecastData.splice(0, self.forecastData.length);
                }
            });
        };

    }];

    return {
        restrict: 'EA',
        templateUrl: 'openweathermap.widget.html',
        replace: true,
        scope: {
            'device': '='
        },
        controller: widgetOpenweathermapController,
        controllerAs: '$ctrl',
    };
}]);
