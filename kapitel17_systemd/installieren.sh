#!/bin/sh
# Richtet den Dienst ein (als root ausführen). Repo liegt unter /opt/dds-buch.
set -e
id dds >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin dds
python3.13 -m venv /opt/dds-buch/venv
/opt/dds-buch/venv/bin/pip install cyclonedds==11.1.0
install -d /etc/dds
install -m 644 cyclonedds.xml /etc/dds/cyclonedds.xml
install -m 644 haus-sensor@.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now haus-sensor@keller haus-sensor@garage
systemctl status --no-pager 'haus-sensor@*'
