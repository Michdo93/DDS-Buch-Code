#!/usr/bin/env bash
# Räumt die Namespaces aus netz_aufbauen.sh wieder ab.
ip netns del haus 2>/dev/null || true
ip netns del garage 2>/dev/null || true
