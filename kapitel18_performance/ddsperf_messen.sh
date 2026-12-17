#!/bin/sh
# Vergleichsmessung mit ddsperf (C, gehört zu Cyclone DDS)
# Umlaufzeit: ein Prozess antwortet (pong), der andere misst (ping)
for groesse in 16 1k 64k; do
    ddsperf -D 6 pong >/dev/null 2>&1 &
    sleep 1
    echo "Umlaufzeit $groesse:"
    ddsperf -D 5 ping size $groesse 2>&1 | grep "size" | tail -1 | cut -d' ' -f4-
    wait
done
# Durchsatz: pub schreibt so schnell wie möglich, sub zählt
for groesse in 16 1k 64k; do
    ddsperf -D 6 sub >/tmp/ddsperf_sub.txt 2>&1 &
    sleep 1
    ddsperf -D 5 pub size $groesse >/dev/null 2>&1
    wait
    echo "Durchsatz $groesse:"
    grep "rate" /tmp/ddsperf_sub.txt | tail -1 | cut -d' ' -f4-
done
