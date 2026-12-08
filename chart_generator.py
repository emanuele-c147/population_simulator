import matplotlib.pyplot as plt


def plot_population_trend(population):

    pop_tot = []
    pop_m = []
    pop_f = []
    for record in population.history:
        pop_tot.append(record["final_population"])
        pop_m.append(record["final_males"])
        pop_f.append(record["final_females"])

    font1 = {'family':'sans-serif','size':15}
    font2 = {'family':'sans-serif','color':'darkred', 'size':12}

    plt.title(f"{(population.specie).__name__} population growth", loc='left', fontdict=font1)
    
    plt.xlabel("Years", fontdict=font2)
    plt.ylabel("Population size", fontdict=font2)

    plt.plot(pop_tot)
    plt.plot(pop_m, c='#0000FF', ls='--')
    plt.plot(pop_f, c='#FFC0CB', ls='--')

    plt.grid(axis = 'y')

    plt.show()
