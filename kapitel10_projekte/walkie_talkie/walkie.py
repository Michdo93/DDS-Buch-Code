"""Walkie-Talkie: Alle hören alle – nur sich selbst nicht.

Mit Mikrofon: Enter gedrückt halten heißt hier: Enter drücken, sprechen,
Enter drücken. Mit --sim spricht jeder Teilnehmer einen eigenen Testton.
"""
import argparse
import threading
import time
from dataclasses import dataclass

import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import int16, int32, sequence
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

RATE, BLOCK = 16_000, 320


@dataclass
class Funkspruch(IdlStruct, typename="Funkspruch"):
    sprecher: str
    key("sprecher")
    nr: int32
    werte: sequence[int16]


p = argparse.ArgumentParser()
p.add_argument("name")
p.add_argument("--sim", type=float, default=0, help="Testton in Hz statt Mikrofon")
p.add_argument("--sekunden", type=float, default=2)
p.add_argument("--zuhoeren", type=float, default=6)
args = p.parse_args()

qos = Qos(Policy.Reliability.Reliable(0), Policy.History.KeepLast(16),
          Policy.IgnoreLocal.Participant)          # das eigene Echo ausblenden
t = DomainParticipant()
topic = Topic(t, "Funk", Funkspruch, qos=qos)
sender = DataWriter(t, topic, qos=qos)
empfaenger = DataReader(t, topic, qos=qos)
gehoert = {}


def zuhoeren():
    for f in empfaenger.take_iter(timeout=duration(seconds=args.zuhoeren)):
        werte = np.array(f.werte, dtype=np.int16)
        gehoert.setdefault(f.sprecher, []).append(werte)


horcher = threading.Thread(target=zuhoeren)
horcher.start()
time.sleep(1.0)

if args.sim:
    zeit = np.arange(int(args.sekunden * RATE)) / RATE
    ton = (np.sin(2 * np.pi * args.sim * zeit) * 6000).astype(np.int16)
    start = time.monotonic()
    for nr in range(len(ton) // BLOCK):
        sender.write(Funkspruch(args.name, nr, ton[nr * BLOCK:(nr + 1) * BLOCK].tolist()))
        time.sleep(max(0.0, start + (nr + 1) * BLOCK / RATE - time.monotonic()))
else:
    import sounddevice as sd
    input("Enter: sprechen ...")
    with sd.InputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=BLOCK) as s:
        stopp = threading.Event()
        threading.Thread(target=lambda: (input("Enter: fertig"), stopp.set())).start()
        nr = 0
        while not stopp.is_set():
            block, _ = s.read(BLOCK)
            sender.write(Funkspruch(args.name, nr, block[:, 0].tolist()))
            nr += 1

horcher.join()
for sprecher, bloecke in sorted(gehoert.items()):
    alles = np.concatenate(bloecke).astype(float)
    frequenz = np.argmax(np.abs(np.fft.rfft(alles))) * RATE / len(alles)
    print(f"{args.name} hörte {sprecher}: {len(bloecke)} Blöcke, {frequenz:.0f} Hz")
