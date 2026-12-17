"""Umlaufzeit mit DDS, ZeroMQ und MQTT – gleiches Verfahren, gleiche Paketgröße.

Aufruf:  python umlauf.py <dds|zmq|mqtt> <ping|pong> [bytes]
"""
import statistics
import sys
import time

TECHNIK, ROLLE = sys.argv[1], sys.argv[2]
GROESSE = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
RUNDEN, AUFWAERMEN = 2000, 50


def auswerten(zeiten):
    zeiten.sort()
    print(f"{TECHNIK:5} {GROESSE:>6} B  Median {statistics.median(zeiten):6.0f} µs  "
          f"99 % {zeiten[int(len(zeiten) * 0.99) - 1]:6.0f} µs")


def messen(senden, empfangen):
    nutzlast = bytes(GROESSE)
    zeiten = []
    for nr in range(RUNDEN + AUFWAERMEN):
        start = time.perf_counter_ns()
        senden(nutzlast)
        empfangen()
        if nr >= AUFWAERMEN:
            zeiten.append((time.perf_counter_ns() - start) / 1000)
    auswerten(zeiten)


def dds():
    from cyclonedds.core import (InstanceState, ReadCondition, SampleState,
                                 ViewState, WaitSet)
    from cyclonedds.domain import DomainParticipant
    from cyclonedds.pub import DataWriter
    from cyclonedds.sub import DataReader
    from cyclonedds.topic import Topic
    from cyclonedds.util import duration

    from paket import QOS, Paket
    t = DomainParticipant()
    hin, zurueck = ("Ping", "Pong") if ROLLE == "ping" else ("Pong", "Ping")
    writer = DataWriter(t, Topic(t, hin, Paket), qos=QOS)
    reader = DataReader(t, Topic(t, zurueck, Paket), qos=QOS)
    warten = WaitSet(t)
    warten.attach(ReadCondition(reader, SampleState.NotRead | ViewState.Any
                                | InstanceState.Any))

    def empfangen():
        while True:
            warten.wait(duration(seconds=5))
            proben = reader.take(N=1)
            if proben:
                return proben[0]

    while (writer.get_publication_matched_status().current_count == 0
           or reader.get_subscription_matched_status().current_count == 0):
        time.sleep(0.05)
    if ROLLE == "ping":
        messen(lambda d: writer.write(Paket(d)), empfangen)
    else:
        for _ in range(RUNDEN + AUFWAERMEN):
            writer.write(empfangen())


def zmq():
    import zmq as z
    ctx = z.Context()
    if ROLLE == "ping":
        s = ctx.socket(z.REQ)
        s.connect("tcp://127.0.0.1:5555")
        messen(s.send, s.recv)
    else:
        s = ctx.socket(z.REP)
        s.bind("tcp://127.0.0.1:5555")
        for _ in range(RUNDEN + AUFWAERMEN):
            s.send(s.recv())


def mqtt():
    import queue
    import socket

    import paho.mqtt.client as m
    eingang = queue.Queue()
    client = m.Client(m.CallbackAPIVersion.VERSION2)
    client.on_message = lambda c, u, nachricht: eingang.put(nachricht.payload)
    client.connect("127.0.0.1", 1883)
    # Nagle-Algorithmus aus: kleine Pakete sofort senden statt sammeln
    client.socket().setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    hin, zurueck = ("test/ping", "test/pong") if ROLLE == "ping" else (
        "test/pong", "test/ping")
    client.subscribe(zurueck, qos=1)
    client.loop_start()
    time.sleep(0.5)                                  # Abo ist beim Broker angekommen
    if ROLLE == "ping":
        messen(lambda d: client.publish(hin, d, qos=1), eingang.get)
    else:
        for _ in range(RUNDEN + AUFWAERMEN):
            client.publish(hin, eingang.get(), qos=1)
        time.sleep(0.5)
    client.loop_stop()


{"dds": dds, "zmq": zmq, "mqtt": mqtt}[TECHNIK]()
