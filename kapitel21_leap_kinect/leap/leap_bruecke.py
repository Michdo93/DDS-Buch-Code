"""Leap Motion LM-010 -> DDS. Mit --sim ohne Gerät (synthetische Hand).

Topics:  Leap/Hand    eine Instanz je Hand, ~110 Bilder/s  (LIVE)
         Leap/Status  Verbindung und Gerät                 (ZUSTAND)
"""
import argparse
import math
import queue
import threading
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from handtypen import LIVE, ZUSTAND, Hand, LeapStatus

EINGANG = queue.Queue(maxsize=256)


def abgeben(probe):
    """Aus dem Tracking-Thread an den Hauptthread übergeben, nie blockieren."""
    try:
        EINGANG.put_nowait(probe)
    except queue.Full:
        pass                            # neuere Bilder sind wichtiger


def echtes_geraet(stopp):
    """Liest das Gerät über die LeapC-Python-Bindings von Ultraleap."""
    import leap

    class Zuhoerer(leap.Listener):
        def on_device_event(self, event):
            abgeben(LeapStatus(True, str(event.device.get_info().serial), "desktop"))

        def on_device_lost_event(self, event):
            abgeben(LeapStatus(False, "", "desktop"))

        def on_tracking_event(self, event):
            for h in event.hands:
                p, v = h.palm.position, h.palm.velocity
                abgeben(Hand(
                    seite="links" if "left" in str(h.type).lower() else "rechts",
                    bild_nr=int(event.tracking_frame_id),
                    position=[p.x, p.y, p.z], geschwindigkeit=[v.x, v.y, v.z],
                    pinch=h.pinch_strength, grab=h.grab_strength,
                    finger_gestreckt=sum(d.is_extended for d in h.digits),
                    zeit_ns=0))

    verbindung = leap.Connection()
    verbindung.add_listener(Zuhoerer())
    with verbindung.open():
        verbindung.set_tracking_mode(leap.TrackingMode.Desktop)
        stopp.wait()


def simulation(stopp, fps=110.0):
    """Rechte Hand kreist; alle 2 s ein Pinch, in Sekunde 4-5 eine Faust,
    in Sekunde 6-7 eine Wischbewegung nach rechts."""
    abgeben(LeapStatus(True, "SIMULIERT", "desktop"))
    nr, start = 0, time.monotonic()
    while not stopp.wait(1 / fps):
        t = time.monotonic() - start
        phase = t % 8
        wischen = 6 <= phase < 7
        x = -200 + 400 * (phase - 6) if wischen else 120 * math.sin(t * 1.5)
        vx = 400.0 if wischen else 180 * math.cos(t * 1.5)
        faust = 4 <= phase < 5
        nr += 1
        abgeben(Hand("rechts", nr, [x, 200 + 40 * math.cos(t * 1.5), 0.0],
                     [vx, -60 * math.sin(t * 1.5), 0.0],
                     1.0 if (t % 2) < 0.4 else 0.0, 1.0 if faust else 0.0,
                     0 if faust else 5, 0))


def main():
    parser = argparse.ArgumentParser(description="Leap Motion -> DDS")
    parser.add_argument("--sim", action="store_true", help="ohne Gerät")
    parser.add_argument("--sekunden", type=float, default=0, help="0 = unbegrenzt")
    args = parser.parse_args()

    t = DomainParticipant()
    hand_writer = DataWriter(t, Topic(t, "Leap/Hand", Hand), qos=LIVE)
    status_writer = DataWriter(t, Topic(t, "Leap/Status", LeapStatus), qos=ZUSTAND)

    stopp = threading.Event()
    quelle = simulation if args.sim else echtes_geraet
    threading.Thread(target=quelle, args=(stopp,), daemon=True).start()
    print(f"Leap-Brücke läuft ({'Simulation' if args.sim else 'LeapC'})", flush=True)

    start, gesendet = time.monotonic(), 0
    try:
        while not args.sekunden or time.monotonic() - start < args.sekunden:
            try:
                probe = EINGANG.get(timeout=0.1)
            except queue.Empty:
                continue
            if isinstance(probe, Hand):
                probe.zeit_ns = time.time_ns()
                hand_writer.write(probe)
                gesendet += 1
            else:
                status_writer.write(probe)
    except KeyboardInterrupt:
        pass
    stopp.set()
    print(f"{gesendet} Handbilder in {time.monotonic() - start:.1f} s gesendet")


if __name__ == "__main__":
    main()
