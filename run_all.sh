#!/bin/sh
# Runs every experiment in order (several hours in total; Garden needs about 8 GB of memory). See README for the conversion tool.
set -e
python3 00_download_scenes.py
SCENES="Guitar Biker Skull Relic Halo Apartment Lizard Racoon Hotel Truck Garden"
for s in $SCENES; do
  python3 01_scenes_and_quality.py $s
  python3 02_conversion.py $s
  python3 03_edits.py $s
  python3 04_detection.py $s
  python3 13_low_bits.py $s
done
python3 05_unseen_scenes.py
for s in Guitar Biker Skull Relic Halo Lizard; do python3 06_security.py $s; done
for s in Guitar Biker Skull Relic Halo; do python3 07_capacity.py $s; done
python3 08_speed.py
python3 09_model.py
python3 10_rounded_originals.py
python3 11_figures.py
python3 12_tables.py
