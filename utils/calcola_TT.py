
def calcola_TT(sequenza_fabbrica: list, t_processo: list, due_date: list):

    """Calcola la total tardiness delle sequenze no-wait per fabbrica."""

    tempi_m1 = t_processo[0] 
    tempi_m2 = t_processo[1] 
    tempi_m3 = t_processo[2]
    tardiness = 0

    for sequenza in sequenza_fabbrica:
        fine_m1 = fine_m2 = fine_m3 = 0

        for job in sequenza:
            p1 = tempi_m1[job]
            p2 = tempi_m2[job]
            p3 = tempi_m3[job]

            inizio = max(fine_m1, fine_m2 - p1, fine_m3 - p1 - p2)

            fine_m1 = inizio + p1
            fine_m2 = fine_m1 + p2
            fine_m3 = fine_m2 + p3

            ritardo = fine_m3 - due_date[job]
            if ritardo > 0:
                tardiness += ritardo

    return tardiness

def calcola_TT_fabbrica(sequenza: list, t_processo: list, due_date: list):

    """Calcola la tardiness di una sola fabbrica."""
    
    return calcola_TT([sequenza], t_processo, due_date)