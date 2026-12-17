from utils.creatore_file import crea_risultati_analisi

'''
File utilizzato per lanciare l'euristica 10 volte per ogni istanza con seed diversi,
crea i file in cui sono salvati i risultati e un file di riassunto
'''

if __name__ == "__main__":
    crea_risultati_analisi("instances",120)