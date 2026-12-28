# Sert la page de l'atelier du son sur ce PC seulement, et range le son envoye dans le projet et dans le jeu.
# Lance par « Atelier du son.bat ». S'arrete tout seul 15 minutes apres la fermeture de la page. Avec --reste il ne s'arrete pas.
import base64, glob, json, os, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ICI = os.path.dirname(os.path.abspath(__file__)); PROJET = os.path.normpath(os.path.join(ICI, '..', '..')); PORT = 8747; URL = 'http://127.0.0.1:%d/' % PORT
JEU = os.path.join(os.environ['LOCALAPPDATA'], 'BeamNG', 'BeamNG.drive', 'current', 'mods', 'unpacked', 'cherrier_rally2'); MOD = os.path.join(PROJET, 'Mod', 'cherrier_rally2')
SONS = os.path.join('art', 'sound', 'cherrier_rally2'); FICHE = 'cherrier_rally2_atelier.json'; FAV = os.path.join(ICI, 'favoris.json')
vu = time.time()

def ecrire(p, octets):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p + '.tmp', 'wb').write(octets); os.replace(p + '.tmp', p)

def un_wav(t):
    w = base64.b64decode(t, validate=True)
    if w[:4] != b'RIFF' or len(w) > 3_000_000: raise ValueError('son illisible')
    return w

def poser(d):
    nom = ''.join(c for c in str(d['nom']) if c.isprintable() and c not in '"\\')[:40] or 'Mon son'
    # des noms de fichiers neufs a chaque envoi : le jeu garde les anciens sons en memoire
    base = 'atelier_%d' % int(time.time())
    if d.get('soupape'):                       # un freinage entier par niveau d'anti-lag ; le calculateur fait tomber la pression a chaque ouverture (instant, part de pression qui reste)
        g = d['soupape']; wavs = {}; niveaux = []
        if len(g['niveaux']) != 3: raise ValueError('son illisible')
        for j, n in enumerate(g['niveaux']):
            if not 1 <= len(n['prises']) <= 6: raise ValueError('son illisible')
            prises = []
            for i, x in enumerate(n['prises']):
                if not 1 <= len(x['beats']) <= 80: raise ValueError('son illisible')
                f = '%s_n%d_%d.wav' % (base, j + 1, i); wavs[f] = un_wav(x['son'])
                prises.append({'file': f, 'length': round(float(x['length']), 3), 'beats': [[round(float(t), 4), round(float(q), 4)] for t, q in x['beats']]})
            niveaux.append({'open': round(float(n['open']), 4), 'takes': prises})
        fiche = {'file': base, 'name': nom, 'gate': {'fall': round(float(g['fall']), 2), 'levels': niveaux}}
    else:
        duree = float(d['duree'])
        if not .2 < duree < 12: raise ValueError('son illisible')
        wavs = {base + '.wav': un_wav(d['wav'])}; fiche = {'file': base + '.wav', 'length': round(duree, 3), 'name': nom}
    fiche = json.dumps(fiche, indent=2, ensure_ascii=False).encode('utf8')
    ici_jeu = os.path.isdir(JEU); vieux = False
    if ici_jeu and d.get('soupape'):           # un calculateur d'avant la soupape resterait muet avec ce son : on ne touche pas au jeu
        try: vieux = 'one.takes' not in open(os.path.join(JEU, 'vehicles', 'vivace', 'lua', 'controller', 'cherrier_rally2_ecu.lua'), encoding='utf8').read()
        except OSError: vieux = True
        ici_jeu = not vieux
    for sons, veh in [(os.path.join(PROJET, 'Outils', 'sources_racine', SONS), os.path.join(PROJET, 'Outils', 'sources')), (os.path.join(MOD, SONS), os.path.join(MOD, 'vehicles', 'vivace'))] + ([(os.path.join(JEU, SONS), os.path.join(JEU, 'vehicles', 'vivace'))] if ici_jeu else []):
        for f, w in wavs.items(): ecrire(os.path.join(sons, f), w)
        ecrire(os.path.join(veh, FICHE), fiche)
        for v in glob.glob(os.path.join(sons, 'atelier_*.wav')):
            if os.path.basename(v) not in wavs:
                try: os.remove(v)
                except OSError: pass          # le jeu le tient encore ouvert : il partira au prochain envoi
    ecrire(os.path.join(ICI, 'dans_le_jeu.json'), json.dumps({'nom': nom, 'fichier': base, 'reglages': d['reglages']}, indent=1, ensure_ascii=False).encode('utf8'))
    return {'ok': True, 'jeu': ici_jeu, 'vieux': vieux, 'fichier': base}

class Page(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def repond(self, code, corps, genre='application/json'):
        if not isinstance(corps, bytes): corps = json.dumps(corps).encode('utf8')
        self.send_response(code); self.send_header('Content-Type', genre + '; charset=utf-8'); self.send_header('Content-Length', str(len(corps))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(corps)
    def permis(self):                          # seulement notre page : aucun autre site ne peut envoyer cet en-tete ici
        return self.headers.get('Host') in ('127.0.0.1:%d' % PORT, 'localhost:%d' % PORT) and self.headers.get('X-Atelier') == '1'
    def do_GET(self):
        global vu
        if self.path == '/': vu = time.time(); return self.repond(200, open(os.path.join(ICI, 'index.html'), 'rb').read(), 'text/html')
        if self.path == '/etat' and self.permis():
            vu = time.time(); return self.repond(200, {'ok': True, 'soupape': True, 'favoris': json.load(open(FAV, encoding='utf8')) if os.path.exists(FAV) else []})
        self.repond(404, {'ok': False})
    def do_POST(self):
        global vu
        n = int(self.headers.get('Content-Length') or 0)
        if not self.permis() or n > 5_000_000: return self.repond(403, {'ok': False, 'erreur': 'refuse'})
        vu = time.time()
        try:
            d = json.loads(self.rfile.read(n))
            if self.path == '/jeu': return self.repond(200, poser(d))
            if self.path == '/favoris': ecrire(FAV, json.dumps(d, indent=1, ensure_ascii=False).encode('utf8')); return self.repond(200, {'ok': True})
            self.repond(404, {'ok': False})
        except Exception as e: self.repond(500, {'ok': False, 'erreur': str(e)})

if __name__ == '__main__':
    ThreadingHTTPServer.allow_reuse_address = False
    try: s = ThreadingHTTPServer(('127.0.0.1', PORT), Page)
    except OSError: s = None                   # deja ouvert : il suffit de rouvrir la page
    if '--sans-page' not in sys.argv: webbrowser.open(URL)
    if s:
        threading.Thread(target=s.serve_forever, daemon=True).start()
        while '--reste' in sys.argv or time.time() - vu < 900: time.sleep(5)
