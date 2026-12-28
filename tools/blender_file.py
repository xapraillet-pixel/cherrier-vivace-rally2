"""File d'attente commune a toutes les sessions : un seul Blender a la fois, sur 5 coeurs sur 10.
Le PC chauffe et n'a que 16 Go : deux rendus en meme temps le saturent.

    python Outils/blender_file.py -b -P Outils/baie_apercu.py -- final 24 pres_turbo

Memes arguments que blender.exe. Attend son tour, puis rend le code de sortie de Blender.
Si le pilote d'essai joue (BeamNG ouvert) ou si D:/rallye2_pause.txt existe, rien ne demarre : code de sortie 75.
Le verrou est un verrou de fichier Windows : il tombe tout seul si le programme est coupe.
"""
import ctypes, msvcrt, os, subprocess, sys, time

BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
VERROU = r'D:\rallye2_blender.verrou'
COEURS = 5
PAUSE = r'D:\rallye2_pause.txt'


def en_pause():
    if os.path.exists(PAUSE):
        return 'pause demandee'
    t = subprocess.run(['tasklist', '/fo', 'csv', '/nh'], capture_output=True).stdout
    return 'BeamNG est ouvert' if b'BeamNG.drive' in t else ''


def refus():
    m = en_pause()
    if m:
        print('blender_file : %s, le pilote d'essai a besoin du PC. Rien lance, reessayer plus tard.' % m, flush=True)
    return m


def main():
    if refus():
        return 75
    f = open(VERROU, 'a+')
    debut = time.time()
    while True:
        try:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            break
        except OSError:
            if time.time() - debut < 3:
                print('blender_file : un autre rendu tourne, attente', flush=True)
            time.sleep(3)
    if time.time() - debut > 3:
        print('blender_file : attendu %d s' % (time.time() - debut), flush=True)
    if refus():
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        return 75
    p = subprocess.Popen([BLENDER, '-t', str(COEURS)] + sys.argv[1:],
                         creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    # certains scripts imposent 8 fils : la limite de coeurs passe au-dessus
    k = ctypes.windll.kernel32
    k.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    if not k.SetProcessAffinityMask(int(p._handle), (1 << COEURS) - 1):
        print('blender_file : limite de coeurs refusee', flush=True)
    try:
        return p.wait()
    except KeyboardInterrupt:
        p.kill()
        return 1
    finally:
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == '__main__':
    sys.exit(main())
