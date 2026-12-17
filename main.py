from pathlib import Path

from utils.creatore_istanze import crea_istanza_singola
from ottimizzazione.euristica import euristica


def main():

    '''Risolve una singola istanza con un solo seed e salva il risultato su file'''

    percorso="instances/"+input("Inserire nome file: ")
    if not Path(percorso).is_file():
        raise SystemExit(f"Errore: il file '{percorso}' non esiste")
    
    try:
        durata=int(input("Inserire durata: "))
    except ValueError:
        print("Errore: il valore inserito non è un numero intero.")
        raise SystemExit()
    if durata <= 0:
        raise SystemExit(f"Errore: durata deve essere positiva, ricevuto {durata}")


    try:
        seed=int(input("Inserire seed: "))
    except ValueError:
        print("Errore: il valore inserito non è un numero intero.")
        raise SystemExit()

    #Crea l'oggetto istanza
    try:
        istanza = crea_istanza_singola(percorso, Path(percorso).stem)
    except (ValueError, OSError) as errore:
        raise SystemExit(f"Errore: '{percorso}' non e' un'istanza valida -> {errore}")

    cartella = Path("results_seed_singolo")
    cartella.mkdir(parents=True, exist_ok=True)

    #Chiama l'euristica
    sequenze, tardiness = euristica(istanza, durata=durata, seed=seed)

    #Formatta i dati richiesti, li stampa e crea un file per salvarli
    righe = [
        f"know tardiness: {istanza.tardiness}",
        f"opt tardiness: {tardiness}",
        "jobs sch:",
    ]
    for i, sequenza in enumerate(sequenze, start=1):
        righe.append(f"factory {i}: {','.join(str(j) for j in sequenza)}")

    testo = "\n".join(righe)
    print(testo)

    nome_file = f"result_{istanza.id}_seed_{seed}_durata_{durata}.txt"
    (cartella / nome_file).write_text(testo + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()