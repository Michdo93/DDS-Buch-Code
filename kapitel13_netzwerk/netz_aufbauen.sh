#!/usr/bin/env bash
# Zwei "Rechner" auf einem Linux-Rechner: Netzwerk-Namespaces haus und garage,
# verbunden über ein virtuelles Kabel (veth). Braucht root und iproute2.
set -euo pipefail
ip netns add haus
ip netns add garage
ip link add veth-haus type veth peer name veth-garage
ip link set veth-haus netns haus
ip link set veth-garage netns garage
ip -n haus addr add 10.10.0.1/24 dev veth-haus
ip -n garage addr add 10.10.0.2/24 dev veth-garage
for ns in haus garage; do
  ip -n $ns link set lo up
  ip -n $ns link set veth-$ns up
  ip -n $ns link set veth-$ns multicast on
done
echo "haus = 10.10.0.1, garage = 10.10.0.2"
