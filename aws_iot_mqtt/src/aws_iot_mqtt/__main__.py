from pump_control_common.logger import get_logger

from aws_iot_mqtt.service import Service

SERVICE_NAME = "aws_iot_mqtt"
logger = get_logger(SERVICE_NAME)


if __name__ == "__main__":
    logger.info(f"Starting Service {SERVICE_NAME}")

    s = Service(SERVICE_NAME, logger)
    s.start()
