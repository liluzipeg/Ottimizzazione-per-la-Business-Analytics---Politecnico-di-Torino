from collections import Counter
from pathlib import Path
import random
import statistics
import sys
import re

from utils.creatore_istanze import crea_istanze
from ottimizzazione.euristica import euristica

'''
Funzioni per la creazione dei file con le soluzioni dell'euristica
'''


def estrai_numero(istanza):

    '''Estrae il primo numero intero dal nome dell'istanza (es. 'istance_12' -> 12), None se non c'è.'''

    match = re.search(r"\d+", str(istanza.id))
    return int(match.group()) if match else None


def crea_chiavi(istanze):

    '''
    Associa a ogni istanza il nome usato nei file di output:
    il numero se è unico, altrimenti il nome completo (evita sovrascritture).
    '''

    conteggio = Counter(estrai_numero(ist) for ist in istanze)
    chiavi = {}

    for istanza in istanze:
        numero = estrai_numero(istanza)
        if numero is not None and conteggio[numero] == 1:
            chiavi[istanza.id] = str(numero)
        else:
            chiavi[istanza.id] = str(istanza.id)

    return chiavi


def salva_risultati_istanza(istanza, chiave, risultati_seed, seed_falliti=(), cartella="results_for_analysis"):

    '''Scrive riepilogo statistico e soluzioni dei seed in un file .txt'''

    Path(cartella).mkdir(parents=True, exist_ok=True)

    valori = [tardiness for _, _, tardiness in risultati_seed]
    media = statistics.mean(valori)
    varianza = statistics.variance(valori) if len(valori) > 1 else 0.0
    differenza = media - istanza.tardiness

    righe = [
        f"tardiness media: {media}",
        f"varianza: {varianza}",
        f"know tardiness: {istanza.tardiness}",
        f"differenza: {differenza}",
    ]

    if seed_falliti:
        righe.append(f"seed falliti: {','.join(str(s) for s in seed_falliti)}")

    for seed, sequenze, tardiness in risultati_seed:
        righe.append(f"----------------------- seed: {seed} -----------------------")
        righe.append(f"tardiness: {tardiness}")
        righe.append("job scheduling:")
        for i, sequenza in enumerate(sequenze, start=1):
            righe.append(f"factory {i}: {','.join(str(j) for j in sequenza)}")

    percorso = Path(cartella) / f"results_istance_{chiave}.txt"
    percorso.write_text("\n".join(righe) + "\n", encoding="utf-8")

    return media, varianza


def crea_risultati_analisi(
    cartella_istanze="instances",
    durata=120,
    n_seed=10,
    da_istanza=50,
    file_csv="results_summary.csv",
):

    '''Crea e gestisce i file con i risultati di ogni istanza e il file csv di riassunto'''

    if not 1 <= n_seed <= 10_000:
        raise ValueError(f"n_seed deve essere tra 1 e 10000, ricevuto {n_seed}")
    if durata <= 0:
        raise ValueError(f"durata deve essere positiva, ricevuto {durata}")
    if not Path(cartella_istanze).is_dir():
        raise FileNotFoundError(f"La cartella '{cartella_istanze}' non esiste")

    tutte = crea_istanze(cartella_istanze)
    chiavi = crea_chiavi(tutte)

    istanze = []
    for ist in tutte:
        numero = estrai_numero(ist)
        if numero is None:
            if da_istanza <= 1:
                istanze.append(ist)
            else:
                print(f"Saltata (nessun numero nel nome): {ist.id}")
        elif numero >= da_istanza:
            istanze.append(ist)

    if not istanze:
        print(f"Nessuna istanza trovata in '{cartella_istanze}' a partire da {da_istanza}")
        return

    intestazione = "istanza;known tardiness;media tardiness;varianza tardiness"
    percorso_csv = Path(file_csv)
    percorso_csv.parent.mkdir(parents=True, exist_ok=True)

    # le righe già presenti vengono sempre conservate
    righe_csv = [intestazione]
    if percorso_csv.exists():
        righe_csv += [
            r for r in percorso_csv.read_text(encoding="utf-8").splitlines()
            if r.strip() and not r.startswith("istanza;")
        ]

    for n, istanza in enumerate(istanze, start=1):
        print(f"[{n}/{len(istanze)}] {istanza.id} ...", flush=True)
        seeds = random.sample(range(10_000), n_seed)
        risultati_seed = []
        seed_falliti = []

        for s, seed in enumerate(seeds, start=1):
            try:
                sequenze, tardiness = euristica(istanza, durata=durata, seed=seed)
            except Exception as errore:
                seed_falliti.append(seed)
                print(f"    [{s}/{n_seed}] seed={seed} -> ERRORE: {errore!r}", file=sys.stderr, flush=True)
                continue
            risultati_seed.append((seed, sequenze, tardiness))
            print(f"    [{s}/{n_seed}] seed={seed} -> tardiness: {tardiness}", flush=True)

        if not risultati_seed:
            print(f"    Nessun seed riuscito per {istanza.id}, risultati non salvati", file=sys.stderr)
            continue

        chiave = chiavi[istanza.id]
        media, varianza = salva_risultati_istanza(istanza, chiave, risultati_seed, seed_falliti)
        righe_csv = [r for r in righe_csv if not r.startswith(f"{chiave};")]
        righe_csv.append(f"{chiave};{istanza.tardiness};{media};{varianza}")
        percorso_csv.write_text("\n".join(righe_csv) + "\n", encoding="utf-8")