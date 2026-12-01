#!/bin/zsh
typeset -a ACTIVE
ACTIVE=("bme280" "lis3dh" "ccs811" "pmsa003i" "veml7700")
for ((i = 1; i <= $#ACTIVE; i++)) do
   ./thing_json.py $ACTIVE[i]  
done;

