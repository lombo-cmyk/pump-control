import importlib
import logging
from unittest.mock import patch

import pytest
from gpiozero import Device
from gpiozero.pins.mock import MockFactory


@pytest.fixture
def temperature_device_module(monkeypatch):
    # Import the driver without attempting to load Linux kernel modules.
    with monkeypatch.context() as environment:
        environment.setenv("W1THERMSENSOR_NO_KERNEL_MODULE", "1")
        return importlib.import_module("air_control.temperature.device")


@pytest.fixture
def mock_temp_sensor(temperature_device_module):
    with patch.object(
        temperature_device_module, "W1ThermSensor", autospec=True
    ) as mock_temp_sensor:
        yield mock_temp_sensor


@pytest.fixture
def settings(monkeypatch):
    settings = {
        "INPUT_ACTUATOR": False,
        "INPUT_ACTUATOR_PIN": 17,
        "OUTPUT_ACTUATOR": False,
        "OUTPUT_ACTUATOR_PIN": 27,
        "TEMPERATURE_IN": False,
        "TEMPERATURE_IN_ID": "inside",
        "TEMPERATURE_OUT": False,
        "TEMPERATURE_OUT_ID": "outside",
    }
    monkeypatch.setattr("air_control.service.config", settings)
    return settings


@pytest.fixture
def service(settings):
    from air_control.service import Service

    return Service("air_control", logging.getLogger("air_control.service"))


@pytest.fixture
def gpio(monkeypatch):
    factory = MockFactory()
    monkeypatch.setattr(Device, "pin_factory", factory)
    yield factory
    factory.close()
