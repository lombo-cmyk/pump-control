FROM python:3.11-bookworm

WORKDIR /usr/src/app

# Move the requirements files first
# If they're the same - pip installation will used cached data and speed up building
COPY ./pump_control_common/requirements.txt requirements/common.txt
RUN pip install -r ./requirements/common.txt
COPY ./aws_iot_mqtt/requirements.txt requirements/service.txt
RUN pip install -r ./requirements/service.txt

COPY ./pump_control_common/ pump_control_common/
COPY ./aws_iot_mqtt/ aws_iot_mqtt/

RUN pip install ./pump_control_common ./aws_iot_mqtt
RUN mkdir -p /var/logs

ENV TZ="Europe/Warsaw"

CMD ["python", "-m", "aws_iot_mqtt"]
