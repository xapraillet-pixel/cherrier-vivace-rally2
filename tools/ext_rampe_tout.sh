#!/bin/bash
# Refait tout : modele, cuisson, planche, fichiers du jeu, controles. A relancer si le capot ou le pare-chocs changent.   bash Outils/ext_rampe_tout.sh
cd "$(dirname "$0")/.." && python Outils/ext_rampe.py && python Outils/blender_file.py -b -P Outils/ext_rampe_cuisson.py -- 2048 | grep -E "remplissage|Error" && python Outils/ext_rampe_textures.py && python Outils/ext_calandre_haut.py && python Outils/ext_tuyau.py && python Outils/ext_rampe_jeu.py && python Outils/ext_rampe_controle.py
