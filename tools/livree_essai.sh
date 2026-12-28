#!/bin/bash
# bash Outils/livree_essai.sh vues echantillons largeur colonnes
cd "$(dirname "$0")/.."; python Outils/livree_dessin.py D:/rallye2_livree/planche.png && python Outils/blender_file.py -b -P Outils/livree_rendu.py -- D:/rallye2_livree/planche.png D:/rallye2_livree/essai $1 $2 $3 2>&1 | grep -iE "error|Traceback|line " ; python Outils/livree_planche_vues.py D:/rallye2_livree/essai/p.jpg 1900 ${4:-2} $(echo $1 | tr ',' '\n' | sed 's#.*#D:/rallye2_livree/essai/livree_&.jpg#')
