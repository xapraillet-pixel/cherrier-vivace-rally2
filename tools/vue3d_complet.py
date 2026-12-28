# Page 3D de la voiture COMPLETE telle qu'elle est montee (carrosserie, roues, pneus, noms).   python Outils/vue3d_complet.py <dossier vivace assemble>
# Contient des modeles et des images du jeu : page privee uniquement, jamais dans le depot ni en partage.
import os, sys, json, base64, shutil, subprocess, numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..').replace('\\', '/') + '/'; V = sys.argv[1].rstrip('/') + '/'
T = 'D:/rallye2_vue3d/complet/'; OUT = 'D:/rallye2_vue3d/page_complete/'; os.makedirs(OUT, exist_ok=True); ECH = 2.5/32767
s = open(R + 'Outils/presentation_scene.py', encoding='utf8').read().replace("T = 'D:/rallye2_pres/'", "T = %r" % T)
for c in ('gravel', 'asphalt'):
    sys.argv = ['x', V, c]; exec(compile(s, 'scene', 'exec'), {'__file__': R + 'Outils/presentation_scene.py'})
Q = json.load(open(T + 'mats.json'))
ALIAS = {**{'cherrier_rally2_brake_disc_' + c: 'cherrier_rally2_brake_disc' for c in ('FL', 'FR', 'RL', 'RR')}, 'Generic_racing_interior': 'generic_racing_interior',
         **{'vivace_' + c: 'vivace_lights' for c in ('brakelight_L', 'brakelight_R', 'chmsl', 'drl_signal_L', 'drl_signal_R', 'highbeam', 'lowbeam', 'reverselight', 'signal_L', 'signal_R', 'taillight')}}
def matj(f):
    for k, m in json.load(open(f, encoding='utf8')).items(): Q.setdefault(ALIAS.get(k, k), dict(etages=[x for x in m.get('Stages', []) if x], transparent=m.get('translucent') or m.get('alphaTest'), deux=m.get('doubleSided')))
matj(V + 'cherrier_rally2_brakes.materials.json')

# ---- textures et matieres
def chemin(f):
    if not f or f[0] == '@': return None
    for p in (f, V + os.path.basename(f), T + 'tex/' + os.path.basename(f).split('.')[0]):
        if os.path.exists(p): return p
    k = os.path.basename(f).lower(); k = os.path.splitext(k)[0]
    return next((T + 'tex/' + x for x in os.listdir(T + 'tex') if os.path.splitext(x)[0].lower() == k), None)
FAIT = {}
def img(src, gris=False, taille=1024, alpha=None):
    cle = (src, alpha)
    if cle in FAIT: return FAIT[cle]
    nom = 't%02d.%s' % (len(FAIT), 'png' if alpha else 'jpg'); i = Image.open(src); i = i.convert('RGB'); i.thumbnail((taille, taille), Image.LANCZOS)
    if alpha: i.putalpha(Image.open(alpha).convert('L').resize(i.size, Image.LANCZOS)); i.save(OUT + nom, optimize=True)
    else: i.save(OUT + nom, quality=83, optimize=True)
    FAIT[cle] = nom; return nom
def orm(ao, r, m):
    cle = ('orm', ao, r, m)
    if cle not in FAIT:
        c = [(Image.open(p).convert('L') if p else Image.new('L', (8, 8), d)).resize((1024, 1024), Image.LANCZOS) for p, d in ((ao, 255), (r, 255), (m, 255))]
        FAIT[cle] = 't%02d.jpg' % len(FAIT); Image.merge('RGB', c).save(OUT + FAIT[cle], quality=80, optimize=True)
    return FAIT[cle]
M, UV = {}, {}
def matiere(m):
    a = ALIAS.get(m, m)
    if m == 'vivace': return 'livree'
    if a == 'cherrier_rally2_screen': return 'ecran'
    if a.startswith('mirror'): return 'miroir'
    if a in ('generic_rallyparts', 'vivace_int_stripped', 'generic_racing_interior'): return 'noir'
    if 'glass' in a and a != 'cherrier_rally2_lamp_glass': return 'verre'
    if a == 'cherrier_rally2_lamp_glass': return 'verre_phare'
    if a in M: return a
    if a == 'cherrier_rally2_crew':
        M[a] = dict(c=img(V + 'cherrier_rally2_works_crew_b.color.png', alpha=V + 'cherrier_rally2_works_crew_o.data.png', taille=1024), test=.43, rough=.38, metal=0, double=1); UV[a] = 'u'; return a
    q = Q.get(a, {}); E = q.get('etages') or [{}]; s = E[0]; f = chemin(s.get('baseColorMap') or s.get('colorMap')); op = chemin(s.get('opacityMap')); d = {}
    UV[a] = 'v' if s.get('baseColorMapUseUV') == 1 else 'u'
    fc = s.get('baseColorFactor') or s.get('diffuseColor')
    if fc: d['color'] = fc[:3]
    if not f and not fc: print('  sans image', a)
    if f: d['c'] = img(f, alpha=op, taille=2048 if a.endswith(('cockpit', 'dash', 'engine_bay', 'tools')) else 1024)
    meme = lambda k: (s.get(k + 'UseUV') or 0) == (s.get('baseColorMapUseUV') or 0)       # une image posee sur d'autres UV que la couleur ferait des motifs : ecartee
    if chemin(s.get('normalMap')) and meme('normalMap'): d['n'] = img(chemin(s['normalMap']))
    ao, ro, me = (chemin(s.get(k)) if meme(k) else None for k in ('ambientOcclusionMap', 'roughnessMap', 'metallicMap'))
    if ao or ro or me: d['o'] = orm(ao, ro, me)
    d['rough'] = float(s.get('roughnessFactor', 1 if ro else .5)); d['metal'] = float(s.get('metallicFactor', 1 if me else 0))
    if op: d['test' if 'window' not in a else 'fondu'] = .35
    elif q.get('transparent') and s.get('opacityFactor') not in (None, 0): d['fondu'] = 1; d['opacity'] = float(s['opacityFactor'])
    if q.get('deux'): d['double'] = 1
    M[a] = d; return a

# ---- pieces
def zone(pi, n):
    p = pi + ' ' + n
    a = lambda *x: any(k in p for k in x)
    if pi.startswith(('wheel_', 'tire_', 'vivace_brake_')): return 'roues'
    if a('tierod', 'steeringboot'): return 'dessous'
    if a('int_stripped', 'tailgate_int'): return 'exterieur'                      # habillage de la coque
    if a('spare', 'tool', 'cabin_kit', 'stands') and not a('cage_fittings'): return 'coffre'
    if a('light_pod', 'hood_lamp', 'corner_light', 'brake_scoop', 'brake_duct', 'brake_hose', 'rallylights'): return 'rampe'
    if a('rollcage', 'cage_fittings'): return 'arceau'
    if a('dashboard', 'display', 'control_panel', 'ecu', 'pdu', 'loom'): return 'dash'
    if a('seat', 'harness', 'steer', 'shift', 'handbrake', 'pedal', 'door_card', 'doorpanel', 'rear_net', 'int_stripped', 'grp_mirror', 'footrest', 'tailgate_int'): return 'habitacle'
    if a('engine', 'turbo', 'radiator', 'radfan', 'intercooler', 'exhaust', 'manifold', 'intake', 'transmission', 'transaxle', 'gearbox'): return 'moteur'
    if a('underguard', 'underbody', 'fueltank', 'coilover', 'beam', 'diff', 'driveshaft', 'halfshaft', 'hub', 'arm', 'sway', 'strut', 'suspension', 'subframe', 'mechanical'): return 'dessous'
    return 'exterieur'
b64 = lambda x: base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
def rec(z, n, m, P, N, U, W=None, sorte=None):
    N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); p = np.round(P/ECH).astype('<i2'); q = np.round(N*127).astype('i1'); u, w = [np.zeros((len(p), 2), '<f4') if x is None else np.nan_to_num(x).astype('<f4') for x in (U, W)]
    k = np.concatenate((p.astype('i8'), q.astype('i8'), np.round(u*65536).astype('i8'), np.round(w*65536).astype('i8')), 1); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    d = dict(z=z, n=n, m=m, t=len(p)//3, p=b64(p[i]), q=b64(q[i]), u=b64(u[i]), i=b64(inv.ravel().astype('<u4')))
    if W is not None: d['w'] = b64(w[i])
    if sorte: d['s'] = sorte
    return d
L, SOL = [], {}
for cfg, sorte in (('gravel', 'terre'), ('asphalt', 'asphalte')):
    Z = np.load(T + 'scene_%s.npz' % cfg)
    for k in Z.files:
        if k[-1] != 'p': continue
        _, n, m, pi, _ = k.split('|'); b = k[:-1]
        if pi.startswith(('occupant_', 'vivace_licenseplate')) or m in ('glass_invisible', 'glass_cracks') or n.endswith('_dmg') or 'glass' in n and n.endswith('_int'): continue
        roue = pi.startswith(('wheel_', 'tire_', 'vivace_brake_'))
        if cfg == 'asphalt' and not roue: continue
        if pi.startswith('tire_'): SOL[sorte] = min(SOL.get(sorte, 9), float(Z[k][:, 2].min()))
        a = matiere(m); U = Z[b + UV.get(a, 'u')]
        if a == 'livree': U, W = Z[b + 'v'], Z[b + 'u']
        else: W = None
        L.append(rec(zone(pi, n), n.replace('cherrier_rally2_', ''), a, Z[k], Z[b + 'n'], U if np.isfinite(U).any() else Z[b + 'u'], W, sorte if roue else None))
open(OUT + 'pieces.json', 'w', encoding='utf8', newline='\n').write('[\n' + ',\n'.join(json.dumps(x, separators=(',', ':')) for x in L) + '\n]\n')
json.dump(dict(mats=M, sol=SOL), open(OUT + 'matieres.json', 'w', encoding='utf8'), separators=(',', ':'))
z = {}; [z.__setitem__(x['z'], z.get(x['z'], 0) + x['t']) for x in L if x.get('s') != 'asphalte']; print(z, sum(z.values()))
for a in sorted({(x['z'], x['n']) for x in L}): print(a[0] + ':' + a[1], end='  ')

# ---- la page : celle d'avant, avec les matieres lues dans matieres.json et les roues a leur place
for f in ('ecran.js', 'raceware.png', 'livree_c.jpg'): shutil.copy('D:/rallye2_vue3d/page/' + f, OUT + f)
for f in ('caisse_c.jpg', 'caisse_o.jpg'): shutil.copy('D:/rallye2_vue3d/textures_locales/' + f, OUT + f)
t = open('D:/rallye2_vue3d/page/index.html', encoding='utf8').read()
def remplace(a, b, fin=None):
    global t
    assert t.count(a) == 1, a
    i = t.index(a); j = i + len(a) if fin is None else t.index(fin, i); t = t[:i] + b + t[j:]
remplace('  const MAT = {', '''  const DESC = await (await fetch("matieres.json")).json();
  const MAT = {ecran: new THREE.MeshBasicMaterial({map: ecran, toneMapped: false}), noir: uni(.012, .012, .013, {roughness: .42}), miroir: uni(.85, .85, .85, {metalness: 1, roughness: .03}),
    verre: uni(.012, .016, .017, {roughness: .03, transparent: true, opacity: .26, depthWrite: false}), verre_phare: uni(.03, .03, .035, {roughness: .05, transparent: true, opacity: .14, depthWrite: false}),
    livree: new THREE.MeshPhysicalMaterial({color: new THREE.Color(.56, .56, .56), envMapIntensity: .8, map: tex("livree_c.jpg", 1), roughness: .38, clearcoat: 1, clearcoatRoughness: .06, side: THREE.DoubleSide})};
  for (const [n, d] of Object.entries(DESC.mats)) {
    const o = d.o && tex(d.o, 0, 1), m = new THREE.MeshStandardMaterial({roughness: d.rough, metalness: d.metal});
    if (d.color) m.color.setRGB(d.color[0], d.color[1], d.color[2]);
    if (d.c) m.map = tex(d.c, 1, 1); if (d.n) m.normalMap = tex(d.n, 0, 1); if (o) { m.aoMap = m.roughnessMap = m.metalnessMap = o; }
    if (d.test) m.alphaTest = d.test; if (d.fondu) { m.transparent = true; m.depthWrite = false; if (d.opacity) m.opacity = d.opacity; }
    if (d.double) m.side = THREE.DoubleSide; MAT[n] = m;
  }
  { const fond = tex("caisse_c.jpg", 0, 1); MAT.livree.aoMap = tex("caisse_o.jpg", 0, 1);
    MAT.livree.onBeforeCompile = s => { s.uniforms.fond = {value: fond}; s.fragmentShader = s.fragmentShader.replace("#include <map_pars_fragment>", "#include <map_pars_fragment>\\nuniform sampler2D fond;").replace("#include <map_fragment>", "#include <map_fragment>\\n  vec3 tole = texture2D(aoMap, vUv2).rgb, fd = texture2D(fond, vUv2).rgb, brut = vec3(pow(fd.r, 2.2));\\n  diffuseColor.rgb = mix(brut, diffuseColor.rgb, tole.b) * mix(.35, 1.0, tole.r);").replace("#include <roughnessmap_fragment>", "float roughnessFactor = mix(max(tole.g, .08), roughness, tole.b);").replace("#include <metalnessmap_fragment>", "float metalnessFactor = fd.g * (1.0 - tole.b);"); }; }
''', fin='  function applique() {\n    for')
# les deux blocs (matieres, puis creation des pieces) sont separes dans la page d'origine : on remet la creation des pieces
pieces = open('D:/rallye2_vue3d/page/index.html', encoding='utf8').read(); i = pieces.index('  const FANTOME = '); j = pieces.index('  const ECH = 2.5 / 32767')
corps = pieces[i:j] + '''  const ECH = 2.5 / 32767, l = await pieces();
  for (const p of l) {
    const g = new THREE.BufferGeometry(), e = lire(p.p, Int16Array), f = new Float32Array(e.length); for (let i = 0; i < e.length; i++) f[i] = e[i] * ECH;
    g.setAttribute("position", new THREE.BufferAttribute(f, 3)); const q = lire(p.q, Int8Array), h = new Float32Array(q.length); for (let i = 0; i < q.length; i++) h[i] = q[i] / 127; g.setAttribute("normal", new THREE.BufferAttribute(h, 3));
    const u = new THREE.BufferAttribute(lire(p.u, Float32Array), 2); g.setAttribute("uv", u); g.setAttribute("uv2", p.w ? new THREE.BufferAttribute(lire(p.w, Float32Array), 2) : u); g.setIndex(new THREE.BufferAttribute(lire(p.i, Uint32Array), 1));
    const m = ajoute(p, g, MAT[p.m] || MAT.noir); if (p.s) m.userData.sorte = p.s; if (p.s === "asphalte") compte[p.z] -= p.t;
  }
  compte.tout = Object.values(compte).reduce((a, n) => a + n, 0);
  let zone = ZONES[0];
'''
reglages = pieces.index('  // reglages\n'); k = pieces.index('  function applique() {', reglages)
corps += pieces[reglages:k].replace('let zone = ZONES[0], sorte', 'let sorte')
t = t.replace('  function applique() {\n    for', corps.replace('  let zone = ZONES[0];\n', '') + '  function applique() {\n    for', 1)
remplace('if (z === "roues") return new THREE.Vector3(s * (p.m === "freins" ? .55 : 1.1), 0, 0);', 'if (z === "roues") return new THREE.Vector3(s * (/brake|disc|caliper/.test(p.n + p.m) ? .55 : 1.1), 0, 0);\n    if (/^vivace_(body|underbody)/.test(p.n)) return new THREE.Vector3();')
remplace('ombre.position.y = sorte === "terre" ? -.050 : .011;', 'ombre.position.y = DESC.sol[sorte] - .006;')
remplace('if (compte.caisse) { ZONES[0].texte = "La voiture entière, avec la carrosserie du jeu retouchée."; }\n  else { ZONES[0].texte += " Sans la carrosserie d\'origine : ses modèles sont à BeamNG."; }', 'ZONES[0].texte = "La voiture entière, telle qu\'elle est montée dans la version complète.";')
a = t.index('const ZONES = ['); b = t.index('const NOMS = {')
ZN = [('tout', 'Toute la voiture', [3.25, -4.05, 1.85], [0, -.02, .56], '', "Rien n'est validé tant que tu ne l'as pas essayé en jeu."),
      ('exterieur', 'Carrosserie', [3.35, -4.15, 1.8], [0, 0, .58], 'Caisse, panneaux, vitres avec les noms, feux, rétros, aileron et bavettes.', 'Contient des modèles de BeamNG : page à garder pour toi.'),
      ('rampe', 'Rampe et écopes', [1.75, -4.1, 1.35], [0, -1.9, .58], 'Rampe de phares, phares d\'angle et prises d\'air des freins.', 'À essayer en jeu.'),
      ('moteur', 'Moteur', [1.2, -3.15, 1.65], [.04, -1.5, .50], 'Moteur, turbo, boîte et radiateurs.', ''),
      ('habitacle', 'Habitacle', [2.05, -1.95, 2.1], [.02, .02, .58], 'Baquets, harnais, volant, pédalier, leviers et garnitures.', 'À essayer en jeu.'),
      ('dash', 'Dash et boutons', [.20, 1.12, 1.42], [-.02, -.55, .70], 'Les écrans tournent avec le même code que dans le mod ; les valeurs sont une démonstration.', 'Clics à essayer en jeu.'),
      ('arceau', 'Arceau', [2.4, -2.0, 1.95], [0, .22, .8], 'Arceau et ses mousses.', ''),
      ('coffre', 'Coffre et outils', [1.25, 2.6, 1.75], [0, .85, .62], 'Roue de secours, cric, outils, extincteurs.', 'À essayer en jeu.'),
      ('dessous', 'Trains et dessous', [2.3, -3.0, -1.1], [0, -.1, .2], 'Amortisseurs, trains, transmission, réservoir et protections.', ''),
      ('roues', 'Roues', [2.35, -2.15, .72], [.86, -1.342, .33], 'Jantes, pneus du jeu et freins. Le bouton « Jantes asphalte » change le montage.', 'À revoir en jeu.')]
t = t[:a] + 'const ZONES = ' + json.dumps([dict(id=i, nom=n, cam=c, but=v, texte=x, etat=e) for i, n, c, v, x, e in ZN], ensure_ascii=False) + ';\n' + t[b:]
open(OUT + 'index.html', 'w', encoding='utf8', newline='\n').write(t)
print('\n', len(os.listdir(OUT)), 'fichiers,', sum(os.path.getsize(OUT + f) for f in os.listdir(OUT))//1024, 'Ko')
