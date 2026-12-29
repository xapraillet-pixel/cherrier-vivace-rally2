# Verifie un dossier fait par envoi_complet.py : maillages, matieres, textures, groupes, triangles, chemins personnels.   python Outils/envoi_verif.py <dossier>
import os, sys, re, json, glob; I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import montage as M, jb
S = sys.argv[1] + '/cherrier_rally2'; M.MOD = S + '/vehicles/vivace'; M.T = sys.argv[1] + '/essai'; vrai = M.prepare; M.prepare = lambda: (vrai(), {})[1]; V = '-v' in sys.argv; sys.argv = ['x'] + ['-v']*V; M.main()
import shutil; shutil.rmtree(M.T, ignore_errors=True)
for f in glob.glob(S + '/**/*', recursive=True):
    if f.lower().endswith(('.json', '.pc', '.jbeam')):
        try: jb.parse(open(f, encoding='utf8').read())
        except Exception as e: print('FICHIER ILLISIBLE', f, e)
    if f.lower().endswith(('.jbeam', '.json', '.lua', '.html', '.js', '.pc', '.dae', '.css', '.txt')) and re.search(r'xava|Users[\\/]|Desktop', open(f, encoding='utf8', errors='ignore').read(), re.I): print('CHEMIN PERSONNEL', f)
from PIL import Image
for f in glob.glob(S + '/**/*.png', recursive=True):                                       # le jeu refuse (« Import failed ») toute texture dont un cote n'est pas une puissance de 2 : numeros invisibles, essai du 29/12/2026
    t = Image.open(f).size
    if re.search(r'\.(color|data|normal)\.png$', f) and any(c & (c - 1) or c < 16 for c in t): print('TEXTURE REFUSEE PAR LE JEU', os.path.basename(f), t)
print('taille Mo', sum(os.path.getsize(f) for f in glob.glob(S + '/**/*', recursive=True) if os.path.isfile(f))//2**20)
