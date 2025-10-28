from var_pkt import pacchetto
from generazione_t import *
import numpy as np 
import heapq
import matplotlib.pyplot as plt
from collections import deque
import time

def count(k, counts):   #conteggio Nvolte nel k stato
    if k in counts:
        counts[k] += 1
    else:
        counts[k] = 1


def main():
    normalized_Pk = [] # Pk normalizzata, tutte le liste lunghe uguali
    Lq, Ls, Wq, Ws , rho, Pk= [], [], [], [], [], [] #liste per Wq, Ws, Ls, Lq per le varie simulazioni
    lam_arrivi = int(input("inserire valore iniziale di lambda: ")) #scelta valore iniziale lambda
    mu_uscite = int(input("inserire valore iniziale di mu: "))  #scelta valore iniziale mu
    N_sim = int(input("inserisci numeri di simulazioni desiderate: "))  #numero simulazioni totale
    t_totale = int(input("inserire durata di ogni simulazione(100, 1000, 10000...): "))  #tempo totale ogni simulazione

    for k in range(N_sim):
        eventi_totali = 0   #somma di tutti i counts(usata per Pk più avanti)
        P = {}  #lista Pk per sim_corrente di ogni stato
        counts = {} #lista di N volte ogni stato
        '''N_pkts = []  #lista per media pkts nel sistema(inutilizzita per ora)
        N_coda = []  #lista per media pkts nella coda'''
        pkts = []   #lista memorizzazione pacchetti
        eventi = [] #coda di priorità degli eventi
        FIFO_coda = deque() #coda FIFO per i pacchetti in coda
        ser_libero = True   #flag servitore libero o no
        t_corrente = 0  #t attuale della simulazione
        i = 1
        n = 0
        c = 0

        'N_pkts.append(n)'
        count(n, counts)

        print(f"\ninizio simulazione: {k+1}")
        
        t_arrivo = gen_t_arrivo(t_corrente, lam_arrivi) #creo arrivo pkt1
        heapq.heappush(eventi, (t_arrivo, "arrivo"))    #metto nella coda di priorità l'evento del pkt1

        while eventi:   #solo eventi come condizione per gestire tutti i pacchetti in arrivo fino al t_max
            t_evento, tipo_evento = heapq.heappop(eventi)   #prendo in "carico" l'evento più prossimo
            t_corrente = t_evento
            match tipo_evento:
                case "arrivo":  #se è un arrivo controllo se il servitore è libero
                    n+=1
                    count(n, counts)
                    'N_pkts.append(n)'
                    if ser_libero == True:  #se è libero genero i vari tempi e metto tutti i dati nella lista, metto l'evento "uscita" nella coda di priorità

                        '''print(f"pacchetto arriva al tempo {t_evento:.2f} e va nel servitore")
                        time.sleep(0.5) per rallentare e leggere ogni input(diventa molto lento)'''

                        ser_libero = False
                        t_servizio = gen_t_servizio(mu_uscite)
                        t_uscita = t_servizio + t_corrente
                        heapq.heappush(eventi, (t_uscita, "uscita"))
                        pkts.append(pacchetto(t_corrente, 0, t_servizio))

                    else:   #se è occupato vado a mettere l'evento nella coda FIFO, salvo comunque i dati del pkt per avere i pkt in ordine nella lista

                        '''print(f"pacchetto in attesa al tempo {t_evento:.2f}")
                        time.sleep(0.5) per rallentare e leggere ogni input(diventa molto lento)'''

                        FIFO_coda.append(t_evento)
                        pkts.append(pacchetto(t_corrente, 0, 0))
                        c+=1
                        'N_coda.append(c)'

                    next_arrivo = gen_t_arrivo(t_corrente, lam_arrivi)  #genero un nuovo arrivo
                    if next_arrivo <= t_totale:  #controllo che il nuovo arrivo sia all'interno del t_totale della simulazione, nel caso aggiungo agli eventi
                        heapq.heappush(eventi, (next_arrivo, "arrivo"))

                case "uscita":  #se è un'uscita vado a scrivere il tempo d'uscita a schermo e controllare se la coda è libera o no
                    n-=1
                    count(n, counts)

                    '''N_pkts.append(n)
                    print(f"pacchetto esce dal servitore al tempo {t_evento:.2f}")
                    time.sleep(0.5) per rallentare e leggere ogni input(diventa molto lento)'''

                    if FIFO_coda:   #se è occupata vado a prendere il dato dalla coda e vado a creare l'evento uscita generando il t_servizio

                        '''print(f"pacchetto successivo entra nel servitore a tempo {t_evento:.2f}")
                        time.sleep(0.5) per rallentare e leggere ogni input(diventa molto lento)'''

                        t_arrivo = FIFO_coda.popleft()
                        pkts[i].t_servizio = gen_t_servizio(mu_uscite)
                        t_uscita = t_corrente + pkts[i].t_servizio
                        pkts[i].t_coda = t_corrente - t_arrivo
                        i+=1
                        heapq.heappush(eventi,(t_uscita, "uscita"))
                        '''c-=1
                        N_coda.append(c)'''
                    else:   #se è libera, cambio lo stato del servitore su libero
                        i+=1
                        ser_libero = True
        
        '''Npkt_medio_sistema = sum(N_pkts)/len(N_pkts)'''  
        tempo_medio_nel_sistema = sum(pkt.t_servizio + pkt.t_coda for pkt in pkts) / len(pkts)  #calcolo Ws 
        Npkt_medio_sistema = tempo_medio_nel_sistema * lam_arrivi   #calcolo Ls
        print(f"\n\tLs = {Npkt_medio_sistema: .3f}")    
        print(f"\tWs = {tempo_medio_nel_sistema: .3f}")

        '''Npkt_medio_buffer = sum(N_coda)/len(N_coda)''' 
        tempo_medio_in_coda = sum(pkt.t_coda for pkt in pkts) / len(pkts)   #calcolo Wq
        Npkt_medio_buffer = tempo_medio_in_coda * lam_arrivi    #calcolo Lq
        print(f"\tLq = {Npkt_medio_buffer: .3f}")
        print(f"\tWq = {tempo_medio_in_coda: .3f}")

        eventi_totali = sum(counts.values())    #calcolo Pcoda
        Pcoda = c/eventi_totali
        print(f"\tPcoda = {Pcoda:.3f}")

        rho_sim = lam_arrivi/mu_uscite  #calcolo rho
        print(f"\tRho = {rho_sim: .3f}")
        
        #calcolo Pk per ogni stato
        for x in counts.keys():
            P[x] = counts[x]/eventi_totali

        #vado poi a metterli nelle proprie liste
        Ws.append(tempo_medio_nel_sistema * mu_uscite)
        Wq.append(tempo_medio_in_coda * mu_uscite)
        Ls.append(Npkt_medio_sistema)
        Lq.append(Npkt_medio_buffer)
        rho.append(rho_sim)
        Pk.append(P)

        #stampo tutti i valori teorici per confronto
        print ("\n\tvalori teorici:")
        Npkt_medio_sistema = rho_sim/(1-rho_sim)
        print(f"\n\tLs = {Npkt_medio_sistema: .3f}")
        tempo_medio_nel_sistema = Npkt_medio_sistema/lam_arrivi
        print(f"\tWs = {tempo_medio_nel_sistema: .3f}")
        Npkt_medio_buffer = ((rho_sim)**2)/(1-rho_sim)
        print(f"\tLq = {Npkt_medio_buffer: .3f}")
        tempo_medio_in_coda = Npkt_medio_buffer/lam_arrivi
        print(f"\tWq = {tempo_medio_in_coda: .3f}")
        Pcoda = 1-((1-rho_sim)+(1-rho_sim)*rho_sim)
        print(f"\tPcoda = {Pcoda:.3f}")

        mu_uscite += 0.5    #aumento mu per avere valori diversi di rho a ogni simulazione

    #creazione grafico tempi
    plt.figure(figsize=(12, 6))
    plt.plot(rho, Ws, marker='o', label='muWs', color='blue')
    plt.plot(rho, Wq, marker='x', label='muWq', color='red')
    plt.title('M/M/1: Time')
    plt.xlabel('RHO')
    plt.ylabel('muWs, muWq')
    plt.legend()
    plt.grid()
    plt.show() 

    #creazione grafico pacchetti
    plt.figure(figsize=(12, 6))
    plt.plot(rho, Ls, marker='o', label='Ls', color='blue')
    plt.plot(rho, Lq, marker='x', label='Lq', color='red')
    plt.title('M/M/1: Packets')
    plt.xlabel('RHO')
    plt.ylabel('Ls, Lq')
    plt.legend()
    plt.grid()
    plt.show()

    #normalizzazione Pk
    soglia = 0.00001
    max_k = max(len(Pk_sim) for Pk_sim in Pk)
    for Pk_sim in Pk:
        Pk_list = [Pk_sim.get(k, 0) for k in range(max_k)]
        normalized_Pk.append(Pk_list)
    k_values = list(range(len(Pk[0])))
    
    #creazione grafico Pk
    plt.figure(figsize=(20, 12))
    for i, Pk_sim in enumerate(normalized_Pk):
        plt.bar([k + i * 0.1 for k in k_values], Pk_sim, width=0.1, label=f'Simulazione {i+1}', alpha=0.8)
    plt.xlabel('Numero di pacchetti (k)')
    plt.ylabel('Probabilità (P_k)')
    plt.title('Distribuzione di probabilità P_k per ogni simulazione')
    plt.xticks(k_values)
    max_k = max([k for k, prob in enumerate(Pk_sim) if prob > soglia])
    plt.xlim(0, max_k)
    plt.legend()
    plt.show()

if __name__ == "__main__":
    main()