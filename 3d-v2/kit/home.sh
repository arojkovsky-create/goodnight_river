#!/bin/sh
# home.sh <name> [samples]: build, bake and pack one home
cd "$(dirname "$0")" && python3 $1.py && python3 -W ignore bake_home.py ../out/$1.pkl ../out/$1.glb ${2:-24} 2>/dev/null | grep -E "cool|KB" && python3 pack.py ../out/$1.glb ../out/$1.bin
