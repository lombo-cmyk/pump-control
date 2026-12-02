import logging
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from air_control import service as service_module
from air_control.actuator.device import Actuator
from air_control.actuator.enum import Position
from air_control.actuator.mock import MockActuator
from air_control.temperature.device import TemperatureReader
from air_control.temperature.mock import MockTemperature

LOGGER = logging.getLogger(__name__)


@pytest.mark.parametrize(
    ("inside", "outside", "position"),
    [
        (21.5, 15.0, Position.LEFT),
        (15.0, 21.5, Position.RIGHT),
        (15.0, 15.0, Position.RIGHT),
    ],
)
def test_set_position_job_moves_both_actuators(service, inside, outside, position):
    with (
        patch.object(service.temp_in_sensor, "get_temperature", return_value=inside),
        patch.object(service.temp_out_sensor, "get_temperature", return_value=outside),
    ):
        service.set_position_job()

    assert service.input_actuator.position is position
    assert service.output_actuator.position is position


@pytest.mark.parametrize(
    ("use_input_hardware", "input_type", "output_type"),
    [(True, Actuator, MockActuator), (False, MockActuator, Actuator)],
)
def test_service_configures_actuators(
    settings, gpio, use_input_hardware, input_type, output_type
):
    settings["INPUT_ACTUATOR"] = use_input_hardware
    settings["OUTPUT_ACTUATOR"] = not use_input_hardware

    service = service_module.Service("air_control", LOGGER)

    assert isinstance(service.input_actuator, input_type)
    assert isinstance(service.output_actuator, output_type)
    assert service.input_actuator.pin == settings["INPUT_ACTUATOR_PIN"]
    assert service.output_actuator.pin == settings["OUTPUT_ACTUATOR_PIN"]


@pytest.mark.parametrize(
    ("use_inside_hardware", "inside_type", "outside_type"),
    [
        (True, TemperatureReader, MockTemperature),
        (False, MockTemperature, TemperatureReader),
    ],
)
def test_service_configures_temperature_sensors(
    settings, mock_temp_sensor, use_inside_hardware, inside_type, outside_type
):
    settings["TEMPERATURE_IN"] = use_inside_hardware
    settings["TEMPERATURE_OUT"] = not use_inside_hardware

    service = service_module.Service("air_control", LOGGER)

    assert isinstance(service.temp_in_sensor, inside_type)
    assert isinstance(service.temp_out_sensor, outside_type)
    assert service.temp_in_sensor.device_id == settings["TEMPERATURE_IN_ID"]
    assert service.temp_out_sensor.device_id == settings["TEMPERATURE_OUT_ID"]


def test_service_initializes_configured_indicator(settings, gpio):
    settings["RUNNING_INDICATOR_PIN"] = 22

    service = service_module.Service("air_control", LOGGER)

    assert service.indicator_pin.pin is gpio.pin(22)


@pytest.mark.parametrize("with_indicator", [False, True])
def test_start_registers_jobs_and_runs_pending(monkeypatch, service, with_indicator):
    assert service.indicator_pin is None
    if with_indicator:
        service.indicator_pin = Mock()
    scheduler = service_module.schedule.Scheduler()
    monkeypatch.setattr(service_module, "schedule", scheduler)
    run_pending = Mock()
    monkeypatch.setattr(scheduler, "run_pending", run_pending)
    sleep = Mock(side_effect=InterruptedError)
    monkeypatch.setattr(service_module, "time", SimpleNamespace(sleep=sleep))

    with pytest.raises(InterruptedError):
        service.start()

    expected_jobs = [(10, "seconds", service.set_position_job)]
    if with_indicator:
        expected_jobs.append((2, "seconds", service.indicator_pin.toggle))
    registered_jobs = [
        (job.interval, job.unit, job.job_func.func) for job in scheduler.jobs
    ]
    assert registered_jobs == expected_jobs
    run_pending.assert_called_once_with()
    sleep.assert_called_once_with(1)
