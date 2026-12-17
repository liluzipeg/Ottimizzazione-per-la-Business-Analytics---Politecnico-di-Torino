from model.Fabbrica import Fabbrica
from utils.calcola_TT import calcola_TT
import random
import time


def euristica(istanza, durata=120, seed=0, k_max=6):

    '''
    Algoritmo euristico di ottimizzazione della tardiness basato su un iniziale algoritmo greedy
    seguito da VND e VNS. Presa in input l'istanza ritorna 
    una lista di liste rappresentante la sequenza di job in ogni fabbrica
    e il valore di total tardiness calcolato. 
    '''

    rng = random.Random(seed)
    fine = time.monotonic() + durata
    p = istanza.ptimes
    d = istanza.due_dates
    p1, p2, p3 = p

    # -------------------------------- GREEDY ------------------------------

    P = [p1[j] + p2[j] + p3[j] for j in range(len(d))]

    def chiave(job):
        if P[job] > max(d[job], 0):
            return (0, P[job])
        return (1, d[job])

    candidata = [[] for _ in range(istanza.factory)]
    fabbriche = [Fabbrica(0, 0, 0) for _ in range(istanza.factory)]

    for job in sorted(range(len(d)), key=chiave):
        inizi = [max(f.fine_m1, f.fine_m2 - p1[job], f.fine_m3 - p1[job] - p2[job])
                 for f in fabbriche]
        k = inizi.index(min(inizi))
        f = fabbriche[k]
        f.fine_m1 = inizi[k] + p1[job]
        f.fine_m2 = f.fine_m1 + p2[job]
        f.fine_m3 = f.fine_m2 + p3[job]
        candidata[k].append(job)

    migliore = candidata
    tt_migliore = calcola_TT(candidata, p, d)

    # ------------------------------------- VND + VNS --------------------------------------

    intorni = [inserimento_interno, inserimento_esterno,
               scambio_interno, scambio_esterno]
    k = 1

    while True:
        # ----- VND ------------------
        seq = [s[:] for s in candidata]
        stati = [stati_fabbrica(s, p, d) for s in seq]
        n = 0
        while n < len(intorni) and time.monotonic() < fine:
            for mossa in intorni[n](seq, rng):
                if time.monotonic() >= fine:
                    break

                # confronta solo le fabbriche toccate dalla mossa
                vecchia = sum(stati[f][-1][3] for f, _, _ in mossa)
                nuova = 0
                for f, s, da in mossa:
                    nuova += valuta(s, stati[f], da, p, d, vecchia - nuova)
                    if nuova >= vecchia:
                        break

                if nuova < vecchia:             # first improvement
                    for f, s, _ in mossa:
                        seq[f] = s
                        stati[f] = stati_fabbrica(s, p, d)
                    n = 0                       # primo intorno
                    break
            else:
                n += 1                          # intorno successivo

        # ----------------------VNS---------------------  
        tt = calcola_TT(seq, p, d)
        if tt < tt_migliore:
            migliore, tt_migliore = seq, tt
            k = 1
        else:
            k = k % k_max + 1

        if time.monotonic() >= fine:
            return migliore, tt_migliore

        # -------------------- VNS shaking ---------------------
        candidata = [s[:] for s in migliore]
        for _ in range(k):
            da_f = rng.choice([s for s in candidata if s])
            job = da_f.pop(rng.randrange(len(da_f)))
            a_f = rng.choice(candidata)
            a_f.insert(rng.randrange(len(a_f) + 1), job)

# ---------------------------Ottimizzazioni codice---------------------------------

def stati_fabbrica(seq, p, d):

    """stati[i] = (fine_m1, fine_m2, fine_m3, tardiness) dopo i primi i job."""

    p1, p2, p3 = p
    a = b = c = t = 0
    stati = [(0, 0, 0, 0)]
    for j in seq:
        inizio = max(a, b - p1[j], c - p1[j] - p2[j])
        a = inizio + p1[j]
        b = a + p2[j]
        c = b + p3[j]
        if c > d[j]:
            t += c - d[j]
        stati.append((a, b, c, t))
    return stati


def valuta(seq, stati, da, p, d, limite):

    """
    Tardiness di seq, ricalcolata solo dalla posizione 'da' in poi.
    Si ferma appena raggiunge 'limite': la mossa non puo' piu' migliorare.
    """

    p1, p2, p3 = p
    a, b, c, t = stati[da]
    for i in range(da, len(seq)):
        j = seq[i]
        inizio = max(a, b - p1[j], c - p1[j] - p2[j])
        a = inizio + p1[j]
        b = a + p2[j]
        c = b + p3[j]
        if c > d[j]:
            t += c - d[j]
            if t >= limite:
                return limite
    return t


# ------------------------Vicinati---------------------------------------------

def inserimento_interno(seq, rng):

    """sposta un job in un'altra posizione della stessa fabbrica."""

    for f in rng.sample(range(len(seq)), len(seq)):
        n = len(seq[f])
        for i in rng.sample(range(n), n):
            for h in range(n):
                if h == i or h == i - 1:
                    continue
                nuova = seq[f][:]
                nuova.insert(h, nuova.pop(i))
                yield [(f, nuova, min(i, h))]


def inserimento_esterno(seq, rng):

    """sposta un job in un'altra fabbrica."""

    for f in rng.sample(range(len(seq)), len(seq)):
        for i in rng.sample(range(len(seq[f])), len(seq[f])):
            ridotta = seq[f][:i] + seq[f][i + 1:]
            for g in range(len(seq)):
                if g == f:
                    continue
                for h in range(len(seq[g]) + 1):
                    nuova = seq[g][:h] + [seq[f][i]] + seq[g][h:]
                    yield [(f, ridotta, i), (g, nuova, h)]


def scambio_interno(seq, rng):

    """scambia due job della stessa fabbrica."""

    for f in rng.sample(range(len(seq)), len(seq)):
        n = len(seq[f])
        for i in rng.sample(range(n), n):
            for h in range(i + 1, n):
                nuova = seq[f][:]
                nuova[i], nuova[h] = nuova[h], nuova[i]
                yield [(f, nuova, i)]


def scambio_esterno(seq, rng):

    """scambia due job di fabbriche diverse."""

    for f in rng.sample(range(len(seq)), len(seq)):
        for g in range(f + 1, len(seq)):
            for i in rng.sample(range(len(seq[f])), len(seq[f])):
                for h in range(len(seq[g])):
                    nuova_f, nuova_g = seq[f][:], seq[g][:]
                    nuova_f[i], nuova_g[h] = seq[g][h], seq[f][i]
                    yield [(f, nuova_f, i), (g, nuova_g, h)]