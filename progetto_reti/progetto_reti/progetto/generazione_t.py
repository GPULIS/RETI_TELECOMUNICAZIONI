import numpy as np 

def gen_t_arrivo(t_attuale, lam):
    inter_arrivo = np.random.exponential(1/lam)  #creo un valore t casuale rispetto alla media di interarrivo dei pacchetti
    return t_attuale + inter_arrivo #t_attuale + interarrivo mi darà il t d'arrivo del pacchetto successivo


def gen_t_servizio(mu):
    return np.random.exponential(1/mu) #creo un valore t casuale rispetto alla media di uscita dei pacchetti