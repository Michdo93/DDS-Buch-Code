"""Kinect v1 (Xbox 360) -> DDS. Mit --sim ohne Gerät (synthetische Szene).

Topics:  Kinect/Farbbild   JPEG, 30 Bilder/s           (LIVE)
         Kinect/Tiefe      160 x 120, Millimeter       (LIVE)
         Kinect/Befehl     Neigung und LED, wird gelesen (ZUSTAND)
"""
import argparse
import math
import time

import cv2
import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from kinecttypen import LIVE, ZUSTAND, Farbbild, KinectBefehl, Tiefenbild


def roh_zu_mm(roh):
    """Näherung für den 11-Bit-Rohwert der Kinect v1 (2047 = kein Messwert)."""
    mm = 123.6 * np.tan(roh / 2842.5 + 1.1863)
    return np.where(roh >= 2047, 0, mm).astype(np.uint16)


def verkleinern(mm):
    """640 x 480 -> 160 x 120: je 4 x 4 Pixel der kleinste gültige Abstand."""
    bloecke = mm.reshape(120, 4, 160, 4).swapaxes(1, 2).reshape(120, 160, 16)
    gueltig = np.where(bloecke == 0, 65535, bloecke)
    klein = gueltig.min(axis=2)
    return np.where(klein == 65535, 0, klein).astype(np.uint16)


class Simulation:
    """Farbverlauf und eine Person, die auf den Sensor zu- und wieder weggeht."""

    def __init__(self):
        self.yy, self.xx = np.mgrid[0:480, 0:640]
        self.start = time.monotonic()

    def bilder(self):
        t = time.monotonic() - self.start
        rgb = np.stack([(self.xx + int(t * 60)) % 256, self.yy * 255 // 479,
                        np.full_like(self.xx, 128)], axis=-1).astype(np.uint8)
        roh = np.full((480, 640), 1000, np.uint16)          # Wand in etwa 3 m
        person = int(700 + 250 * (1 + math.sin(t * 0.8)) / 2)  # 0,9 … 2,4 m
        mitte = int(320 + 150 * math.sin(t * 0.5))
        roh[120:440, max(mitte - 60, 0):mitte + 60] = person
        return rgb, roh

    def befehl(self, befehl):
        print(f"(Simulation) Neigung {befehl.neigung_grad:+.0f}°, LED {befehl.led}",
              flush=True)


class Geraet:
    """Echte Kinect über libfreenect (Paket python3-freenect)."""

    def __init__(self):
        import freenect
        self.fn = freenect
        self.ctx = freenect.init()
        self.dev = freenect.open_device(self.ctx, 0)

    def bilder(self):
        rgb, _ = self.fn.sync_get_video()
        roh, _ = self.fn.sync_get_depth()
        return rgb, roh

    def befehl(self, befehl):
        self.fn.set_tilt_degs(self.dev, max(-30.0, min(30.0, befehl.neigung_grad)))
        self.fn.set_led(self.dev, getattr(self.fn, "LED_" + befehl.led.upper()))


def main():
    parser = argparse.ArgumentParser(description="Kinect v1 -> DDS")
    parser.add_argument("--sim", action="store_true", help="ohne Gerät")
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--sekunden", type=float, default=0, help="0 = unbegrenzt")
    args = parser.parse_args()

    t = DomainParticipant()
    farbe = DataWriter(t, Topic(t, "Kinect/Farbbild", Farbbild), qos=LIVE)
    tiefe = DataWriter(t, Topic(t, "Kinect/Tiefe", Tiefenbild), qos=LIVE)
    befehle = DataReader(t, Topic(t, "Kinect/Befehl", KinectBefehl), qos=ZUSTAND)
    quelle = Simulation() if args.sim else Geraet()
    print(f"Kinect-Brücke läuft ({'Simulation' if args.sim else 'libfreenect'})",
          flush=True)

    start, nr, naechstes = time.monotonic(), 0, time.monotonic()
    try:
        while not args.sekunden or time.monotonic() - start < args.sekunden:
            for befehl in befehle.take(N=5):
                quelle.befehl(befehl)
            naechstes += 1 / args.fps
            time.sleep(max(0.0, naechstes - time.monotonic()))
            rgb, roh = quelle.bilder()
            jetzt = time.time_ns()
            _, jpeg = cv2.imencode(".jpg", rgb[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 80])
            farbe.write(Farbbild(nr, 640, 480, jpeg.tobytes(), jetzt))
            tiefe.write(Tiefenbild(nr, 160, 120,
                                   verkleinern(roh_zu_mm(roh)).ravel().tolist(), jetzt))
            nr += 1
    except KeyboardInterrupt:
        pass
    dauer = time.monotonic() - start
    print(f"{nr} Bildpaare in {dauer:.1f} s ({nr / dauer:.1f} pro Sekunde), "
          f"JPEG zuletzt {len(jpeg) // 1024} KiB")


if __name__ == "__main__":
    main()
