import logging
import time

import schedule
from gpiozero import DigitalOutputDevice

from pump_control_common.utils.env import config

from air_control.actuator.base import BaseActuator
from air_control.actuator.device import Actuator
from air_control.actuator.mock import MockActuator
from air_control.temperature.base import BaseTemperature
from air_control.temperature.device import TemperatureReader
from air_control.temperature.mock import MockTemperature


class Service:

    def __init__(self, name: str, logger: logging.Logger):
        self.name = name
        self.logger = logger
        self.input_actuator = self.get_input_actuator()
        self.output_actuator = self.get_output_actuator()
        self.temp_in_sensor = self.get_temperature_in()
        self.temp_out_sensor = self.get_temperature_out()
        self.indicator_pin = self.get_indicator_pin()

    def start(self):
        schedule.every(10).seconds.do(self.set_position_job)
        if self.indicator_pin:
            schedule.every(2).seconds.do(self.indicator_pin.toggle)

        # schedule.every().hour.do(self.set_position_job)
        while True:
            schedule.run_pending()
            time.sleep(1)

    def set_position_job(self):
        temp_in = self.temp_in_sensor.get_temperature()
        temp_out = self.temp_out_sensor.get_temperature()
        if temp_in > temp_out:
            self.input_actuator.move_left()
            self.output_actuator.move_left()
        else:
            self.input_actuator.move_right()
            self.output_actuator.move_right()

    @staticmethod
    def get_indicator_pin() -> DigitalOutputDevice | None:
        p = config.get("RUNNING_INDICATOR_PIN")
        return DigitalOutputDevice(p) if p else None

    def get_input_actuator(self) -> BaseActuator:
        return self._get_actuator("INPUT")

    def get_output_actuator(self) -> BaseActuator:
        return self._get_actuator("OUTPUT")

    def get_temperature_in(self) -> BaseTemperature:
        return self._get_temperature("IN")

    def get_temperature_out(self) -> BaseTemperature:
        return self._get_temperature("OUT")

    def _get_actuator(self, where: str) -> BaseActuator:
        dev_pin = config[f"{where}_ACTUATOR_PIN"]
        if config[f"{where}_ACTUATOR"] is True:
            return Actuator(dev_pin, self.logger)
        return MockActuator(dev_pin, self.logger)

    def _get_temperature(self, where: str) -> BaseTemperature:
        dev_id = config[f"TEMPERATURE_{where}_ID"]
        if config[f"TEMPERATURE_{where}"] is True:
            return TemperatureReader(dev_id, self.logger)
        return MockTemperature(dev_id, self.logger)
