import matplotlib.pyplot as plt


def plot_population_trend(population):

    years = []
    pop_tot = []
    pop_m = []
    pop_f = []

    records = [population.initial_record] + population.history
    for record in records:
        years.append(record["year"])
        pop_tot.append(record["final_population"])
        pop_m.append(record["final_males"])
        pop_f.append(record["final_females"])

    font1 = {'family':'sans-serif','size':15}
    font2 = {'family':'sans-serif','color':'darkred', 'size':12}

    plt.title(f"{population.specie.__name__} population growth", loc='left', fontdict=font1)
    
    plt.xlabel("Years", fontdict=font2)
    plt.ylabel("Population size", fontdict=font2)

    plt.plot(years, pop_tot, c= '#000000', label="Total population")
    plt.plot(years, pop_m, c='#0000FF', ls='--', label="Male population")
    plt.plot(years, pop_f, c='#E75480', ls='--', label="Female population")

    plt.xticks(years)

    plt.grid(axis = 'y')

    plt.legend()

    plt.show()
