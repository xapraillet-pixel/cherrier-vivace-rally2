#!/bin/bash
# modele -> cuisson -> planche -> vues :  bash Outils/baie_tout.sh 32 avant pres_haut
cd "$(dirname "$0")/.."; BL="python Outils/blender_file.py"; F="Error|error|assert|line [0-9]|faces|planche|copies|total|triangles|Saved"
python Outils/baie_moteur.py || exit 1; $BL -b --python-exit-code 1 -P Outils/baie_cuisson.py 2>&1 | grep -E "$F"; [ ${PIPESTATUS[0]} = 0 ] || exit 1
python Outils/baie_textures.py || exit 1; E=$1; shift; [ -n "$1" ] && $BL -b --python-exit-code 1 -P Outils/baie_apercu.py -- final $E "$@" 2>&1 | grep -E "$F"
