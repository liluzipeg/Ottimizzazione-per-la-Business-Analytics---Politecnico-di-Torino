from pathlib import Path
import time
import re
from model.Istanza import Istanza

def crea_istanze(directory_path: str):

    '''Crea una lista di oggetti istanza contenente tutte le istanze di una cartella'''

    cartella = Path(directory_path)
    if not cartella.is_dir():
        raise FileNotFoundError(f"La cartella '{directory_path}' non esiste")

    istanze=[]

    for file_path in sorted(cartella.glob("*.txt"), key=ordine_cartella):
        try:
            istanza = crea_istanza_singola(file_path, file_path.stem)
        except (ValueError, OSError) as errore:
            print(f"Saltato (non e' un'istanza): {file_path.name} -> {errore}")
            continue

        istanze.append(istanza)

    return istanze


def ordine_cartella(file_path):

    '''Ordine per nome con i numeri letti come numeri: 2 viene prima di 10.'''

    parti = re.split(r"(\d+)", file_path.name.lower())
    return [int(x) if x.isdigit() else x for x in parti]


def leggi_lista(riga):

    '''Converte una riga "1,2,3," in una lista di interi'''

    return [int(j) for j in riga.rstrip(",").split(",")]


def controlla_istanza(Factory, ptimes, due_dates, jobs_per_factory, jobs_order):

    '''Solleva ValueError se i dati letti non sono coerenti tra loro'''

    n = len(due_dates)

    if Factory < 1:
        raise ValueError(f"numero di fabbriche non valido ({Factory})")
    if n == 0:
        raise ValueError("due date mancanti")
    if len(ptimes) != 3 or any(len(p) != n for p in ptimes):
        raise ValueError(f"servono 3 righe di tempi con {n} valori ciascuna")
    if sorted(jobs_per_factory) != list(range(1, Factory + 1)):
        raise ValueError(f"righe 'jobs in Factory' non corrispondenti a {Factory} fabbriche")
    if any(q < 0 for q in jobs_per_factory.values()) or sum(jobs_per_factory.values()) != n:
        raise ValueError(f"la somma dei job per fabbrica deve essere {n}")
    if sorted(jobs_order) not in (list(range(n)), list(range(1, n + 1))):
        raise ValueError("sequenza dei job con duplicati, mancanti o fuori intervallo")


def crea_istanza_singola(file_path, k=0):

    '''Legge il file .txt contenente l'istanza e ritorna un oggetto istanza'''

    Factory=0
    ptimes=[]
    due_dates=[]
    tardiness=0
    jobs_per_factory={}
    jobs_order=[]

    file = Path(file_path)

    with open(file, 'r', encoding='utf-8-sig') as f:
        contenuto=f.read()

    righe=[r.strip() for r in contenuto.rstrip().splitlines()]

    len_righe=len(righe)
    if len_righe < 14:
        raise ValueError(f"file vuoto o incompleto ({len_righe} righe)")

    for i in range(len_righe):
        match i:
            case 1:
                Factory=int(righe[i])
            case 4 | 6 | 8:
                ptimes_i=[max(0, int(j)) for j in righe[i].removesuffix(",").split(",")]
                ptimes.append(ptimes_i)
            case 10:
                due_dates = [max(0, int(j)) for j in righe[i].removesuffix(",").split(",")]
            case 12:
                tardiness=int(righe[i])
            case _:
                if i == (len_righe-1):
                    jobs_order = leggi_lista(righe[i])
                elif righe[i].startswith("jobs in Factory"):
                    parti = righe[i].split()
                    if len(parti) < 5:
                        raise ValueError(f"riga {i + 1} incompleta: '{righe[i]}'")
                    fabbrica = int(parti[3].replace(":", ""))
                    if fabbrica in jobs_per_factory:
                        raise ValueError(f"fabbrica {fabbrica} ripetuta")
                    jobs_per_factory[fabbrica] = int(parti[4])

    controlla_istanza(Factory, ptimes, due_dates, jobs_per_factory, jobs_order)

    sequenze = []
    inizio = 0

    for fabbrica in range(1, Factory + 1):
        fine = inizio + jobs_per_factory[fabbrica]
        sequenze.append(jobs_order[inizio:fine])
        inizio = fine

    return Istanza(k,Factory,ptimes,due_dates,tardiness,jobs_per_factory,jobs_order,sequenze)