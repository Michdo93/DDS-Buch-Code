#!/bin/sh
# Misst nacheinander DDS, ZeroMQ und MQTT. Für MQTT muss ein Broker laufen:
#   mosquitto -c mosquitto.conf &
for groesse in 16 1024 16384; do
    for technik in dds zmq mqtt; do
        python umlauf.py $technik pong $groesse &
        sleep 1
        python umlauf.py $technik ping $groesse
        wait
    done
done
