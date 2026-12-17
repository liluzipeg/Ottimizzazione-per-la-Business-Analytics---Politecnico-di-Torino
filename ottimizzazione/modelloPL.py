from mip import Model, xsum, BINARY, INTEGER, CONTINUOUS, MAXIMIZE, MINIMIZE

def modelloPL(istanza):
    mm = Model(sense=MINIMIZE, solver_name="CBC")

    n_jobs=len(istanza.jobs_order)
    n_factory=istanza.factory
    n_macchine=len(istanza.ptimes)
    p = istanza.ptimes
    d=istanza.due_dates

    #Variabili
    x = [[[mm.add_var(var_type=BINARY, name="x({},{},{})".format(i,j,k)) for k in range(n_factory)]for j in range (n_jobs)]for i in range(n_jobs)]
    T = [[mm.add_var(var_type=CONTINUOUS,lb=0,name="T({},{})".format(j,k)) for k in range(n_factory)] for j in range(n_jobs)] 
    C = [[[mm.add_var(var_type=CONTINUOUS,lb=0,name="C({},{},{})".format(j,m,k))for k in range(n_factory)] for m in range(n_macchine)]for j in range(n_jobs)]



    #Funzione obiettivo
    mm.objective =  xsum(T[j][k] for k in range(n_factory) for j in range(n_jobs))

    #Vincoli Comuni
    for i in range(n_jobs):
        mm += xsum(x[i][j][k] for k in range(n_factory) for j in range(n_jobs)) == 1

    for k in range(n_factory): 
        for j in range(n_jobs):
            mm += xsum(x[i][j][k] for i in range(n_jobs)) <= 1

    for k in range(n_factory):
        for j in range(n_jobs-1):
            mm += xsum(x[i][j][k] for i in range(n_jobs)) <= xsum(x[i][j+1][k] for i in range(n_jobs))

    #Vincoli  di flusso
    for k in range(n_factory):
        for j in range(n_jobs):
            mm += C[j][0][k] >= xsum((p[0][i] * x[i][j][k]) for  i in range(n_jobs))

    for k in range(n_factory):
        for j in range(n_jobs):
            mm += T[j][k] >= C[j][n_macchine-1][k] - xsum((d[i] * x[i][j][k]) for i in range(n_jobs))

    for k in range(n_factory):
        for m in range(n_macchine):
            for j in range(1,n_jobs):
                mm += C[j][m][k] >= C[j-1][m][k] + xsum((p[m][i] * x[i][j][k]) for i in range(n_jobs))

    for k in range(n_factory):
        for m in range(1,n_macchine):
            for j in range(n_jobs):
                mm += C[j][m][k] == C[j][m-1][k] + xsum((p[m][i] * x[i][j][k]) for i in range(n_jobs))

    #Vincolo per le simmetrie
    for k in range(n_factory-1):
        mm += C[n_jobs-1][n_macchine-1][k] >= C[n_jobs-1][n_macchine-1][k+1] 

    mm.verbose=1
    mm.optimize(max_seconds=120)

    if mm.num_solutions > 0:

        # sequenze_fabbrica[k] = job della fabbrica k in ordine di lavorazione

        sequenze_fabbrica = [
            [
                i
                for j in range(n_jobs)
                for i in range(n_jobs)
                if x[i][j][k].x > 0.5
            ]
            for k in range(n_factory)
        ]

        #sequenze_macchine[k][m] = job sulla macchina m della fabbrica k

        sequenze_macchine = [
            [sequenza.copy() for m in range(n_macchine)]
            for sequenza in sequenze_fabbrica
        ]

        for k, sequenza in enumerate(sequenze_fabbrica):
            print(f"Fabbrica {k+1}: {sequenza}")
    else:
        print(f"Nessuna soluzione trovata. Stato: {mm.status}")

    return sequenze_fabbrica









