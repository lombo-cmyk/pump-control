import logging
import time

import schedule

from pump_control_common.utils.env import config

AWS_CONFIG_KEYS = (
    "AWS_MQTT_EP",
    "AWS_MQTT_PORT",
    "AWS_THING_NAME",
    "AWS_CA_CERT",
    "AWS_DEVICE_CERT",
    "AWS_DEVICE_KEY",
)


class Service:

    def __init__(self, name: str, logger: logging.Logger):
        self.name = name
        self.logger = logger
        self.configured = self.validate_aws_config()

    def start(self) -> None:
        if not self.configured:
            self.logger.info("Env not cofigured to connect to AWS. Shutting down...")
            return

        self.logger.info("Mqtt implementation not ready")
        while True:
            schedule.run_pending()
            time.sleep(1)

    @staticmethod
    def validate_aws_config() -> bool:
        values = [config.get(key) for key in AWS_CONFIG_KEYS]
        return all(values)
