import logging
from unittest.mock import patch

import pytest
from gpiozero import Device
from gpiozero.pins.mock import MockFactory

from air_control.actuator.device import Actuator
from air_control.actuator.enum import Position
from air_control.actuator.mock import MockActuator

LOGGER = logging.getLogger(__name__)


@pytest.fixture
def actuator(monkeypatch):
    monkeypatch.setattr(Device, "pin_factory", MockFactory())
    actuator = Actuator(17, LOGGER)
    with actuator.device:
        yield actuator


def test_actuator_sets_gpio_state_for_each_direction(actuator):
    pin = actuator.device.pin
    assert pin.info.name == "GPIO17"
    assert actuator.position is None

    actuator.move_left()
    assert actuator.position is Position.LEFT
    assert pin.state

    actuator.move_right()
    assert actuator.position is Position.RIGHT
    assert not pin.state


def test_actuator_skips_gpio_write_for_current_position(actuator, caplog):
    actuator.move_left()

    with patch.object(actuator.device, "_write") as write:
        actuator.move_left()

    write.assert_not_called()
    assert actuator.position is Position.LEFT
    assert "Cannot move to current position" in caplog.text


@pytest.mark.xfail(
    reason="TODO: move_right() currently propagates GPIO write errors",
    raises=OSError,
    strict=True,
)
def test_failed_gpio_write_preserves_previous_position(actuator):
    actuator.move_left()

    with patch.object(
        actuator.device, "_write", side_effect=OSError("GPIO write failed")
    ):
        actuator.move_right()

    assert actuator.position is Position.LEFT


def test_mock_actuator_updates_position():
    actuator = MockActuator(17, LOGGER)

    actuator.move_right()
    assert actuator.position is Position.RIGHT

    actuator.move_left()
    assert actuator.position is Position.LEFT
