# Petites retouches de nos .dae sans repasser par Blender : ajouter des faces a une piece.
import re, numpy as np
def ajoute(t, nom, mat, P, N, U, F, U2=None):                                             # t : texte du .dae ; P, N, U, U2 : points ajoutes ; F : triangles sur ces points
    a = t.index('<geometry id="%s-mesh"' % nom); b = t.index('</geometry>', a); s = t[a:b]; mt = next(m for m in re.finditer(r'<triangles[^>]*material="([^"]*)"[^>]*count="(\d+)"[^>]*>(.*?)<p>([^<]*)</p>', s, re.S) if re.sub(r'-material$', '', m[1]) == mat)
    inp = [dict(re.findall(r'(\w+)="([^"]*)"', x)) for x in re.findall(r'<input([^>]*)/>', mt[3])]; assert {x['offset'] for x in inp} == {'0'}, nom; p0 = mt[0]; nb = []
    for x in inp:
        k = x['semantic']; so = re.search(r'<vertices id="%s".*?source="#([^"]*)"' % re.escape(x['source'][1:]), s, re.S)[1] if k == 'VERTEX' else x['source'][1:]; D = {'VERTEX': P, 'NORMAL': N}.get(k, U if x.get('set', '0') == '0' else (U2 if U2 is not None else np.zeros((len(P), 2)))); m = re.search(r'(<source id="%s"[^>]*>\s*<float_array[^>]*count=")(\d+)("[^>]*>)([^<]*)(</float_array>.*?<accessor[^>]*count=")(\d+)(")' % re.escape(so), s, re.S); nb.append(int(m[6])); aj = ' '.join('%.6g' % v for v in np.asarray(D, float).ravel())
        s = s[:m.start()] + m[1] + str(int(m[2]) + np.asarray(D).size) + m[3] + m[4].rstrip() + ' ' + aj + m[5] + str(int(m[6]) + len(P)) + m[7] + s[m.end():]
    assert len(set(nb)) == 1; p1 = re.sub(r'count="\d+"', 'count="%d"' % (int(mt[2]) + len(F)), p0, count=1).replace('</p>', ' ' + ' '.join(str(int(i) + nb[0]) for i in np.ravel(F)) + '</p>'); assert s.count(p0) == 1; return t[:a] + s.replace(p0, p1) + t[b:]
