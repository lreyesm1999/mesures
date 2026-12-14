ARG PY=3.13
FROM python:${PY}-slim
COPY requirements.txt requirements-dev.txt /req/
RUN python -m pip install -q --upgrade pip setuptools && python -m pip install -q -r /req/requirements-dev.txt -r /req/requirements.txt && python -m pip check
WORKDIR /lab
