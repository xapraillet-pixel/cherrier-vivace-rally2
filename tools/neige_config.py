# Configuration « Rally2 Snow » : la configuration terre d'une version assemblee, avec les pneus neige et la roue de secours neige.   python Outils/neige_config.py <dossier vehicles/vivace d'une copie> [livrer]
# A relancer apres chaque envoi_complet.py : la configuration suit alors les autres lots. « livrer » : la range aussi dans 3D/montage_pneus_neige/.
import os, sys, json, shutil
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import neige_jeu as J; D = sys.argv[1]; R = I + '/../'
assert os.path.normcase(os.path.abspath(D)) != os.path.normcase(os.path.abspath(R + 'Mod/cherrier_rally2/vehicles/vivace')), 'jamais dans Mod/'
pc = json.load(open(D + '/rally2_gravel.pc', encoding='utf8')); p = pc['parts']
for W in 'FR': p['tire_%s_15x7' % W] = J.PNEU[W]
s = p.get('vivace_trunk_load', '')
if s and 'no_spare' not in s: p['vivace_trunk_load'] = 'cherrier_rally2_boot_2_spares_snow' if '2_spares' in s else 'cherrier_rally2_boot_1_spare_snow'
json.dump(pc, open(D + '/rally2_snow.pc', 'w', encoding='utf8', newline='\n'), indent=1); i = json.load(open(D + '/info_rally2_gravel.json', encoding='utf8')); i.update({'Configuration': 'Rally2 Snow', 'Description': 'Works Rally2 car, snow trim: 15-inch studded tires (384 studs), 32 mm restrictor, 5-speed sequential.', 'Value': i['Value'] + 500, 'Weight': i['Weight'] + 5})
json.dump(i, open(D + '/info_rally2_snow.json', 'w', encoding='utf8', newline='\n'), indent=1)
for x in ('.jpg', '.png'):
    if os.path.exists(D + '/rally2_gravel' + x): print('vignette terre presente, vignette neige a faire :', 'rally2_gravel' + x)
if 'livrer' in sys.argv: [shutil.copyfile(D + '/' + f, J.OUT + '/' + f) for f in ('rally2_snow.pc', 'info_rally2_snow.json')]
print('Rally2 Snow :', {k: v for k, v in p.items() if 'tire' in k or 'trunk_load' in k or k.startswith('wheel_')})
