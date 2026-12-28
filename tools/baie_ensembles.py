# Quel morceau appartient a quel ensemble physique (un maillage = un ensemble).  Nom du maillage -> groupes de noeuds du jeu.
GROUPES = {'engine': ['vivace_engine'], 'turbo': ['vivace_engine', 'vivace_downpipe'], 'gearbox': ['vivace_engine', 'vivace_transmission'], 'airbox': ['vivace_engine', 'vivace_body'],
           'intercooler': ['vivace_intercooler'], 'chargepipes': ['vivace_intercooler', 'vivace_intake', 'vivace_turbo'], 'radiator': ['vivace_radiator'], 'radfan': [],
           'enginebay': ['vivace_enginebay', 'vivace_strutbar'], 'hoses': ['vivace_engine', 'vivace_radiator', 'vivace_enginebay']}
def ens(piece, i, n):
    """piece de baie_moteur, rang du morceau, nombre de morceaux"""
    if piece in ('bloc', 'haut_moteur', 'accessoires_moteur', 'admission', 'carburant'): return 'engine'
    if piece == 'echappement': return 'turbo'
    if piece == 'boite': return 'gearbox'
    if piece == 'air': return 'airbox'
    if piece in ('tetes', 'panneaux'): return 'enginebay'
    if piece == 'radiateur': assert n == 42; return 'radfan' if 27 <= i <= 33 else 'hoses' if i in (39, 41) else 'radiator'
    if piece == 'echangeur': assert n == 17; return 'intercooler' if i < 12 else 'chargepipes'
    if piece == 'bocaux': assert n == 20; return 'engine' if i == 6 else 'hoses' if i in (7, 11, 12, 13, 18) else 'enginebay'
    if piece == 'faisceaux': assert n == 21; return 'enginebay' if i in (0, 17) else 'hoses' if i in (1, 16) else 'engine'
    if piece == 'thermique': assert n == 8; return ('enginebay', 'enginebay', 'turbo', 'turbo', 'enginebay', 'turbo', 'hoses', 'hoses')[i]
    raise KeyError(piece)
