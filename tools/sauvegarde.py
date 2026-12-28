# Une seule sauvegarde : la nouvelle remplace l'ancienne, seulement une fois ecrite et relue.   python Outils/sauvegarde.py
import os, zipfile, time
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); B = os.path.join(R, 'Backup'); os.makedirs(B, exist_ok=True); tmp, fin = os.path.join(B, 'en_cours.zip'), os.path.join(B, 'derniere_version.zip'); n = 0
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
    for d, s, fs in os.walk(R):
        s[:] = [x for x in s if x not in ('Backup', 'Voiture du jeu', 'Rendus', 'References', '__pycache__')]
        for f in fs: p = os.path.join(d, f); z.write(p, os.path.relpath(p, R)); n += 1
z = zipfile.ZipFile(tmp); assert z.testzip() is None and len(z.namelist()) == n; z.close(); os.replace(tmp, fin)
print('%d fichiers, %.1f Mo, %s' % (n, os.path.getsize(fin)/1e6, time.strftime('%d/%m/%Y %H:%M')))
