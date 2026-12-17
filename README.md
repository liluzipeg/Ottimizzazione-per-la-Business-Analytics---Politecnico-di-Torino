# Ottimizzazione per la Business Analytics — Politecnico di Torino

Optimization of a Distributed No-Wait Flow Shop Scheduling Problem (VivaBeverage S.p.A. case study) to minimize total tardiness using MILP and a Greedy + VND/VNS metaheuristic in Python.

---

## Progetto OBA

Euristica per la minimizzazione della total tardiness in un problema di **distributed flow shop no-wait**.

### Versioni Software Utilizzate
- Python 3.15.1
- Librerie: `mip` 2.0.0, standard library

### Esecuzione
```bash
python main.py
```
Il programma chiede:
1. il nome di un'istanza presente in `instances/` (file `.txt`) con estensione
2. il seed
3. la durata in secondi

Al termine mostra la sequenza costruita, la total tardiness e la baseline fornita nell'istanza. Gli stessi dati sono salvati in `results_seed_singolo/`, in un file il cui nome riporta istanza, seed e durata. La cartella contiene già alcuni esempi.

### Esperimenti
`python run.py` risolve tutte le 50 istanze con 10 seed ciascuna, con un limite di 120 secondi per esecuzione.

`results_for_analysis/`: risultati delle esecuzioni, la cartella contiene anche:
- `results_summary.csv`: per ogni istanza, baseline, media e varianza della total tardiness sui 10 seed, la sequenza generata con ogni seed.
- `baseline_ricalcolata.csv`: total tardiness della sequenza presente in ogni istanza, calcolata sostituendo le due date negative con 0, per avere un confronto migliore con i risultati ottenuti con l'euristica.

### Struttura del progetto
| Percorso | Contenuto |
|---|---|
| `main.py` | punto di ingresso dell'ottimizzatore |
| `run.py` | esecuzione di tutti gli esperimenti |
| `ottimizzazione/euristica.py` | euristica (Greedy + VND/VNS) |
| `ottimizzazione/modelloPL.py` | modello PL |
| `model/` | dataclass `Fabbrica` e `Istanza` |
| `utils/calcola_TT.py` | calcolo della total tardiness |
| `utils/creatore_istanze.py` | lettura delle istanze |
| `utils/creatore_file.py` | salvataggio dei risultati |
| `Report (gruppo 5).pdf` | report tecnico del progetto |


