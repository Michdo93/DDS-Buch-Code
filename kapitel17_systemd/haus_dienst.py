"""Ein DDS-Sensor als systemd-Dienst: meldet Bereitschaft, Watchdog, sauberes Ende."""
import os
import signal
import socket
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.topic import Topic

from temperatur import Temperatur


def melden(nachricht):
    """Schickt eine Statusmeldung an systemd (sd_notify), falls es zuhört."""
    adresse = os.environ.get("NOTIFY_SOCKET")
    if not adresse:
        return
    if adresse.startswith("@"):                 # abstrakter Socket
        adresse = "\0" + adresse[1:]
    with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as s:
        s.connect(adresse)
        s.sendall(nachricht.encode())


laeuft = True


def beenden(signum, _frame):
    global laeuft
    print(f"Signal {signal.Signals(signum).name} erhalten, fahre herunter", flush=True)
    laeuft = False


signal.signal(signal.SIGTERM, beenden)
signal.signal(signal.SIGINT, beenden)

name = os.environ.get("SENSOR_NAME", "keller")
takt = float(os.environ.get("TAKT", "1.0"))
teilnehmer = DomainParticipant(qos=Qos(Policy.EntityName(f"dienst-{name}")))
writer = DataWriter(teilnehmer, Topic(teilnehmer, "Temperaturen", Temperatur))
print(f"Sensor {name} gestartet, Takt {takt} s", flush=True)
melden("READY=1\nSTATUS=sendet Temperaturen")

nr = 0
while laeuft:
    writer.write(Temperatur(name, 20.0 + (nr % 5) * 0.1, nr))
    melden(f"WATCHDOG=1\nSTATUS={nr + 1} Werte gesendet")
    nr += 1
    time.sleep(takt)

melden("STOPPING=1")
writer.dispose(Temperatur(name, 0.0, nr))     # Instanz abmelden
print(f"{nr} Werte gesendet, Ende", flush=True)
sys.exit(0)
