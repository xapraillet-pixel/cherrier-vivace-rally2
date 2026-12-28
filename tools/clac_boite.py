# Clac de la boite sequentielle a crabots de la Cherrier. 100 % synthese : la recette de la Tempesta RW1 (RW1/Outils/boite_hydro_synth.py, son a nous), en plus metallique.
# Ce qui change : plus de sifflement hydraulique (ici une tringle), coups plus rapproches, et une couche de metal : 260 petites resonances serrees de 1 a 9 kHz, tres courtes.
# Jamais de note tenue : le pilote d'essai a refuse l'effet « cloche » sur la Tempesta.   python Outils/clac_boite.py [dossier]
import sys, os, wave, numpy as np
SR = 44100; ICI = os.path.dirname(os.path.abspath(__file__)); BORDS = [20, 60, 120, 250, 500, 1000, 2000, 4000, 8000, 16000]
def bande(x, lo, hi):
    F = np.fft.rfft(x, 2*len(x)); f = np.fft.rfftfreq(2*len(x), 1/SR); return np.fft.irfft(F/(1 + (lo/np.maximum(f, 1))**6)/(1 + (f/hi)**6))[:len(x)]
def modes(rng, t, n, lo, hi, tenue):
    s = np.zeros_like(t)
    for f in np.exp(rng.uniform(np.log(lo), np.log(hi), n)):
        s += rng.normal()*(f/100)**-.45*np.sin(2*np.pi*f*np.cumsum(1 + .05*np.exp(-t/.012))/SR + rng.uniform(0, 6.28))*np.exp(-t/(tenue*.046*(f/100)**-.22*rng.uniform(.6, 1.15)))
    return s/np.sqrt((s[:int(.03*SR)]**2).mean())
def choc(rng, dur, durete, tenue=1., metal=1., montee=.0002):
    t = np.arange(int(SR*dur))/SR; s = modes(rng, t, 420, 32, 7000, tenue)                                   # le coup de la Tempesta : carter, arbres, coque
    m = np.zeros_like(t)                                                                                    # le metal : pignons et crabots, acier contre acier
    for f in np.exp(rng.uniform(np.log(1000), np.log(9000), 260)): m += rng.normal()*np.sin(2*np.pi*f*t + rng.uniform(0, 6.28))*np.exp(-t/(tenue*rng.uniform(.010, .030)*(f/2500)**-.4))
    s += metal*m/np.sqrt((m[:int(.02*SR)]**2).mean())
    s += durete*bande(rng.standard_normal(len(t)), 900, 8000)*np.exp(-t/.0035) + 1.2*bande(rng.standard_normal(len(t)), 45, 500)*np.exp(-t/(.034*tenue)); return s*(1 - np.exp(-t/montee))
def poser(b, x, ms, g): i = int(ms*SR/1000); n = min(len(x), len(b) - i); b[i:i + n] += g*x[:n]
def parts(x):
    F = abs(np.fft.rfft(x, 2*len(x)))**2; f = np.fft.rfftfreq(2*len(x), 1/SR); e = np.array([F[(f >= a) & (f < b)].sum() for a, b in zip(BORDS, BORDS[1:])]); return e/e.sum()
def equilibrer(x, cible):
    f = np.fft.rfftfreq(2*len(x), 1/SR); c = np.log(np.sqrt(np.array(BORDS[:-1])*np.array(BORDS[1:]))); cible = np.array(cible)/sum(cible)
    for _ in range(40): x = np.fft.irfft(np.fft.rfft(x, 2*len(x))*np.exp(np.interp(np.log(np.maximum(f, 1)), c, .35*np.log(cible/parts(x))))/(1 + (18/np.maximum(f, 1))**6))[:len(x)]
    return x
def finir(x, serrage, cible, crete=.89):
    x = equilibrer(x, cible); x = equilibrer(np.tanh(serrage*x/abs(x).max()), cible); n = int(.05*SR); x[-n:] *= np.cos(np.linspace(0, np.pi/2, n))**2; x[:12] *= np.linspace(0, 1, 12); return x/abs(x).max()*crete
def adoucir(x, seuil=.20, taux=.5):                               # apres la mise a niveau, sinon elle remet l'attaque en place : seuls les coups au-dessus du seuil baissent, la queue et le timbre restent
    n = 133; e = np.sqrt(np.convolve(x*x, np.hanning(n)/np.hanning(n).sum(), 'same')); g = np.minimum((seuil/np.maximum(e, 1e-6))**taux, 1); return x*np.convolve(g, np.hanning(n)/np.hanning(n).sum(), 'same')
def passage(g, montee=.0011, dur=.55):                          # v2 (27/12/2026) : attaque adoucie, le pilote d'essai trouvait le clac « un peu trop violent » ; v1 = passage(g, .0002, 1.)
    c = lambda rng, d, h, *a: choc(rng, d, h*dur, *a, *([1.]*(2 - len(a))), montee); rng = np.random.default_rng(g); b = np.zeros(int(.40*SR)); d = rng.uniform(-1.5, 1.5)
    poser(b, c(rng, .25, 1., .6), 3, .50)                    # crabots sortis
    poser(b, c(rng, .36, 1.5, .85, 1.2), 25 + d, 1.)         # crabots du rapport suivant : le gros coup
    poser(b, c(rng, .22, 1.2, .6, 1.3), 35 + d, .45)         # rebond des crabots
    poser(b, c(rng, .18, 1., .5, 1.4), 47 + 1.5*d, .20)      # deuxieme rebond, plus petit
    poser(b, c(rng, .25, .3, 1., .4), 62, .22); return b     # transmission qui se tend
def engagement(g):
    rng = np.random.default_rng(g); b = np.zeros(int(.50*SR))
    poser(b, choc(rng, .46, 1.5, 1.05, 1.2), 4, 1.); poser(b, choc(rng, .25, 1.2, .7, 1.3), 19, .5); poser(b, choc(rng, .3, .4, 1.1, .5), 48, .38); poser(b, choc(rng, .2, .8, .5, 1.2), 92, .10); return b
#  % d'energie   20-60 -120 -250 -500 -1k  -2k -4k  -8k -16k
TEMPESTA     = [27, 22, 17, 19, 10, 3.5, 1.0, .2, .03]
DEHORS       = [11, 13, 14, 18, 18, 14, 9, 2.6, .4]
HABITACLE    = [18, 20, 19, 19, 13, 7, 3.2, .7, .1]          # caisse nue, sans insonorisation : bien moins etouffe que la Tempesta
def ecrire(x, p):
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
def lire(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float)/32768
def bilan(nom, x):
    F = abs(np.fft.rfft(x, 2*len(x)))**2; f = np.fft.rfftfreq(2*len(x), 1/SR); e = np.sqrt(np.convolve(x*x, np.ones(441)/441, 'same')); k = np.argmax(e); fin = np.nonzero(e > e.max()/10)[0][-1]
    q = x[k + int(.06*SR):k + int(.16*SR)]; Q = abs(np.fft.rfft(q*np.hanning(len(q))))**2; h = np.fft.rfftfreq(len(q), 1/SR); Q = Q[h > 700]                       # cloche = une note qui reste seule dans la queue, au dessus de 700 Hz
    print('%-22s %3.0f ms, coup le plus fort a %2.0f ms, -20 dB a %3.0f ms, centre %4.0f Hz, au dessus de 1 kHz %4.1f %%, niveau moyen %.3f, note la plus forte de la queue %4.1f %%' % (nom, len(x)/SR*1000, k/SR*1000, fin/SR*1000, (F*f).sum()/F.sum(), 100*parts(x)[5:].sum(), np.sqrt((x**2).mean()), 100*Q.max()/Q.sum()))
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, 'sources_racine', 'art', 'sound', 'cherrier_rally2'); os.makedirs(out, exist_ok=True)
    S = {'gearbox_shift_%d' % (i + 1): finir(passage(g), 1.9, DEHORS) for i, g in enumerate((11, 29, 47))}; S['gearbox_engage'] = finir(engagement(23), 2.1, DEHORS); S['gearbox_cabin'] = finir(passage(11, .0002, 1.), 1.7, HABITACLE); S['gearbox_cabin_shift'] = finir(passage(11), 1.7, HABITACLE)    # gearbox_cabin : engagement a l'arret, inchange
    for n in S:                                             # meme force pour tous : le calculateur dose ensuite selon le regime et les gaz
        S[n] = S[n]*min(.115/np.sqrt((S[n]**2).mean()), .95/abs(S[n]).max())
    for n in S:
        if 'shift' in n: S[n] = adoucir(S[n])
    for n, x in S.items(): ecrire(x, os.path.join(out, n + '.wav')); bilan(n, x)
