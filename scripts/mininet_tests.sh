#!/bin/bash
# Usamos el python del venv con sudo para que tenga los permisos y las librerías
sudo ./.venv/bin/python -m pytest -W ignore::DeprecationWarning mininet/test_upload.py