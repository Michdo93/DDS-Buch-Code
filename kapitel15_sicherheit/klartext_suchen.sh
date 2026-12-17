#!/bin/sh
# Schneidet 6 Sekunden UDP-Verkehr mit und sucht darin nach einem Wort.
# Aufruf: ./klartext_suchen.sh <wort>   (währenddessen Sensor und Anzeige starten)
tshark -i any -a duration:6 -f udp -w mitschnitt.pcapng -q 2>/dev/null
echo "RTPS-Pakete:   $(tshark -r mitschnitt.pcapng -Y rtps 2>/dev/null | wc -l)"
echo "Treffer '$1': $(strings -n 6 mitschnitt.pcapng | grep -c "$1")"
