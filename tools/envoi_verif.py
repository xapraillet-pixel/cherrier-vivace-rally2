# Verifie un dossier fait par envoi_complet.py : maillages, matieres, textures, groupes, triangles, chemins personnels.   python Outils/envoi_verif.py <dossier>
import os, sys, re, json, glob; I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import montage as M, jb
S = sys.argv[1] + '/cherrier_rally2'; M.MOD = S + '/vehicles/vivace'; M.T = sys.argv[1] + '/essai'; vrai = M.prepare; M.prepare = lambda: (vrai(), {})[1]; V = '-v' in sys.argv; sys.argv = ['x'] + ['-v']*V; M.main()
import shutil; shutil.rmtree(M.T, ignore_errors=True)
for f in glob.glob(S + '/**/*', recursive=True):
    if f.lower().endswith(('.json', '.pc', '.jbeam')):
        try: jb.parse(open(f, encoding='utf8').read())
        except Exception as e: print('FICHIER ILLISIBLE', f, e)
    if f.lower().endswith(('.jbeam', '.json', '.lua', '.html', '.js', '.pc', '.dae', '.css', '.txt')) and re.search(r'xava|Users[\\/]|Desktop', open(f, encoding='utf8', errors='ignore').read(), re.I): print('CHEMIN PERSONNEL', f)
print('taille Mo', sum(os.path.getsize(f) for f in glob.glob(S + '/**/*', recursive=True) if os.path.isfile(f))//2**20)
