#!/bin/sh
# Playfair Display and Montserrat (SIL Open Font License), from Google Fonts
set -e
B=https://raw.githubusercontent.com/google/fonts/main/ofl
mkdir -p fonts
curl -fsSL -o fonts/pf.ttf "$B/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf"
curl -fsSL -o fonts/mo.ttf "$B/montserrat/Montserrat%5Bwght%5D.ttf"
