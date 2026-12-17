"""Listener: DDS ruft uns, sobald Daten da sind – in einem eigenen Thread."""
import threading
import time

from cyclonedds.core import Listener
from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from zaehler import Zahl


class ZaehlerListener(Listener):
    def __init__(self):
        super().__init__()
        self.lock = threading.Lock()
        self.summe = 0

    def on_data_available(self, reader):
        for z in reader.take(N=10):
            with self.lock:                     # Hauptprogramm liest summe mit
                self.summe += z.wert
            print(f"Callback in {threading.current_thread().name}: Wert {z.wert}")

    def on_subscription_matched(self, reader, status):
        print("Writer verbunden:", status.current_count)


teilnehmer = DomainParticipant()
listener = ZaehlerListener()
reader = DataReader(teilnehmer, Topic(teilnehmer, "Zaehler", Zahl), listener=listener)
time.sleep(3.0)                                 # Hauptprogramm ist frei
with listener.lock:
    print("Summe:", listener.summe)
