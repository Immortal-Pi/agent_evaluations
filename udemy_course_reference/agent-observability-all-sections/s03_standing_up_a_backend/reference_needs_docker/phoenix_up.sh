#!/bin/sh
# 3.2: Arize Phoenix in one container. UI + OTLP/HTTP on 6006, OTLP/gRPC on 4317.
# NOT RUN for this kit (no Docker daemon used). The command is the one the course runs.
docker run -d -p 6006:6006 -p 4317:4317 --name phoenix arizephoenix/phoenix:latest
