FROM python:3.11-bookworm

WORKDIR /usr/src/app

# Move the requirements files first
# If they're the same - pip installation will used cached data and speed up building
COPY ./pump_control_common/requirements.txt requirements/common.txt
RUN pip install -r ./requirements/common.txt
COPY ./air_control/requirements.txt requirements/service.txt
RUN pip install -r ./requirements/service.txt

COPY ./air_control/ air_control/
COPY ./pump_control_common/ pump_control_common/

RUN pip install ./pump_control_common ./air_control

ENV TZ="Europe/Warsaw"

CMD [ "python", "-m", "air_control" ]
