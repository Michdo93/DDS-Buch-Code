# Data Distribution Service in Python · Begleitcode

Alle Codebeispiele des Buchs **Data Distribution Service in Python – Echtzeit-Datenaustausch
ohne Broker mit Cyclone DDS** von Michael Christian Dörflinger.

Jede Datei, die im Buch abgedruckt ist, liegt hier genau so. Alle Beispiele wurden mit
Python 3.13 und Cyclone DDS 11.1.0 unter Ubuntu getestet.

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-☕-yellow)](https://buymeacoffee.com/Michdo93)

Wenn Ihnen das Buch oder der Code hilft, freue ich mich über einen Kaffee:
<https://buymeacoffee.com/Michdo93>

## Schnellstart

```bash
git clone https://github.com/Michdo93/DDS-Buch-Code.git
cd DDS-Buch-Code
python3.13 -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python kapitel02_erste_schritte/pruefen.py
```

> **Python-Version:** Für Python 3.14 gibt es (Stand Dezember 2026) noch kein
> `cyclonedds`-Paket. Nehmen Sie Python 3.12 oder 3.13 in einer virtuellen Umgebung.
> Auf sehr neuen Linux-Distributionen ist 3.14 oft der Standard – dann Python 3.13
> zusätzlich installieren (z. B. mit `uv python install 3.13` oder `pyenv`).

Die meisten Beispiele bestehen aus zwei Programmen (Writer und Reader). Starten Sie sie
in zwei Terminals im jeweiligen Kapitelordner. Beispiele mit Kamera, Mikrofon, Leap Motion
oder Kinect laufen mit `--sim` auch ohne Hardware.

## Kapitel

| Kapitel | Ordner | Inhalt |
|---|---|---|
| 2 Installation und erste Schritte | `kapitel02_erste_schritte` | Installation prüfen, erste Nachricht |
| 3 Kernkonzepte | `kapitel03_kernkonzepte` | Sensor und Anzeige, Discovery, Domains |
| 4 Datentypen | `kapitel04_datentypen` | Strukturen, Schlüssel und Instanzen, IDL, Typ-Evolution |
| 5 Daten lesen | `kapitel05_lesen` | read/take, Polling, Listener, WaitSet, asyncio |
| 6 QoS I | `kapitel06_qos_grundlagen` | Reliability, History, Durability, unverträgliche QoS |
| 7 QoS II | `kapitel07_qos_erweitert` | Deadline, Liveliness, Lifespan, Ownership, Partition, Zeitfilter |
| 8 Kommunikationsmuster | `kapitel08_muster` | Request/Reply, Pipeline, Zustand und Ereignis |
| 9 Bild und Ton | `kapitel09_medien` | Kamera und Mikrofon streamen |
| 10 Drei Projekte | `kapitel10_projekte` | Kamera-Dashboard, Walkie-Talkie, Bildverarbeitung |
| 11 Filtern und Abfragen | `kapitel11_filtern` | ReadCondition, QueryCondition, Instanzen |
| 12 Nebenläufigkeit | `kapitel12_nebenlaeufigkeit` | Threads und asyncio |
| 13 Netzwerk | `kapitel13_netzwerk` | Zwei Rechner simulieren, Betrieb ohne Multicast |
| 14 Monitoring | `kapitel14_monitoring` | Wächter über eingebaute Topics, RTPS mitschneiden |
| 15 Sicherheit | `kapitel15_sicherheit` | DDS Security: Zertifikate, Governance, Permissions |
| 16 C und Python | `kapitel16_c_und_python` | Gemeinsame IDL, Sensor und Anzeige in C |
| 17 systemd | `kapitel17_systemd` | DDS-Sensor als Dienst mit Watchdog |
| 18 Performance | `kapitel18_performance` | Umlaufzeit, Durchsatz, ddsperf |
| 19 Vergleich | `kapitel19_vergleich` | DDS, ZeroMQ und MQTT gemessen |
| 20 Ausblick ROS 2 | `kapitel20_ausblick_ros2` | Mit ROS-2-Knoten sprechen, ohne ROS 2 |
| 21 Leap Motion und Kinect | `kapitel21_leap_kinect` | Brücken, Gesten, Anwesenheit |

## Besondere Voraussetzungen

- **Kapitel 13:** Netzwerk-Namespaces brauchen `sudo` und das Paket `iproute2`.
- **Kapitel 14:** `tshark` (Wireshark für die Kommandozeile).
- **Kapitel 15 und 16:** Cyclone DDS aus dem Quellcode mit Security-Plugins und `idlc`,
  siehe Buch. Das Python-Paket von PyPI enthält beides nicht.
- **Kapitel 19:** ein lokaler MQTT-Broker (`mosquitto -c mosquitto.conf`).
- **Kapitel 21:** Für echte Geräte die LeapC-Python-Bindings von Ultraleap bzw.
  `python3-freenect`; ohne Geräte `--sim`.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
