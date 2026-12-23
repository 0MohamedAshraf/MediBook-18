FROM python:3.11-slim

WORKDIR /app/services
COPY appointment/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY . .
