import logging

from gpiozero import DigitalOutputDevice

from air_control.actuator.base import BaseActuator
from air_control.actuator.enum import POSITION_TO_STATE, Position


class Actuator(BaseActuator):

    def __init__(self, pin, logger: logging.Logger):
        super().__init__(pin, logger)

        self.device = DigitalOutputDevice(pin=self.pin)

    def _motor_move(self, to_position: Position):
        new_state = POSITION_TO_STATE[to_position]
        self.device._write(new_state)
        self.logger.info(f"Moving to state {new_state}")
