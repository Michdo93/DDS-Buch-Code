"""Wie lange braucht Python allein für das Serialisieren eines Pakets?"""
import time

from messtypen import Paket

print(f"{'Größe':>9} {'serialisieren':>14} {'deserialisieren':>16}")
for groesse in [16, 1024, 16 * 1024, 64 * 1024, 1024 * 1024]:
    paket = Paket(1, 0, bytes(groesse))
    runden = 2000 if groesse <= 16 * 1024 else 50
    start = time.perf_counter()
    for _ in range(runden):
        daten = paket.serialize()
    hin = (time.perf_counter() - start) / runden * 1e6
    start = time.perf_counter()
    for _ in range(runden):
        Paket.deserialize(daten)
    zurueck = (time.perf_counter() - start) / runden * 1e6
    print(f"{groesse:>8} B {hin:>11.0f} µs {zurueck:>13.0f} µs")
