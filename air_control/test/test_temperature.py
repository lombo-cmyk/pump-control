import logging
from unittest.mock import patch

import pytest

from air_control.temperature.mock import MockTemperature

LOGGER = logging.getLogger(__name__)
SENSOR_ID = "sensor-id"


def test_temperature_reader_configures_sensor(
    temperature_device_module, mock_temp_sensor
):
    temperature_device_module.TemperatureReader(SENSOR_ID, LOGGER)

    mock_temp_sensor.assert_called_once_with(
        sensor_type=temperature_device_module.Sensor.DS18B20,
        sensor_id=SENSOR_ID,
    )


@pytest.mark.parametrize(("reading", "expected"), [(19.26, 19.3), (-12.36, -12.4)])
def test_temperature_reader_rounds_reading(
    temperature_device_module, mock_temp_sensor, reading, expected
):
    read_temperature = mock_temp_sensor.return_value.get_temperature
    read_temperature.return_value = reading
    reader = temperature_device_module.TemperatureReader(SENSOR_ID, LOGGER)

    assert reader.get_temperature() == expected
    read_temperature.assert_called_once_with()


def test_mock_temperature_rounds_sample_from_expected_range():
    reader = MockTemperature(SENSOR_ID, LOGGER)

    with patch("air_control.temperature.mock.uniform", return_value=-12.36) as uniform:
        temperature = reader.get_temperature()

    assert temperature == -12.4
    uniform.assert_called_once_with(-20, 30)
