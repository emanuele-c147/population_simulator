import sys
import random
import traceback
import chart_generator
from report_generator import ReportGenerator


YEARS_OF_SIMULATION = 10
STARTING_YEAR = 0


class SimulationDataError(Exception):
    pass



class ImportDataIncongruence(SimulationDataError):
    pass



class Buffalo:

    _ANNUAL_DEATH = 0.05
    _INITIAL_POPULATION = 100
    _FERTILITY_BEGINNING = 3
    _MALE_BIRTH_RATIO = 0.5
    _PESTILENCES = [(2, 0.1), (5, 0.2), (8, 0.05)]
    _INITIAL_POPULATION_DISTRIBUTION = [
        (10, 10),
        (10, 10),
        (10, 10),
        (10, 10),
        (10, 10),
    ]

    _next_id = 0


    def __init__(self, birth_year, gender):
        self.id = Buffalo._next_id
        Buffalo._next_id += 1
        self.gender = gender
        self.birth_year = birth_year
        self.death_year = None


    @property
    def code(self):
        return f"{self.id}-{self.birth_year}-{self.gender}"


    @property
    def is_alive(self):
        return self.death_year is None


    def __str__(self):
        return self.code


    def __repr__(self):
        return f"Buffalo(id={self.id!r}, gender={self.gender!r}, birth_year={self.birth_year!r})"


    def age(self, current_year):
        return current_year - self.birth_year



class Population:

    def __init__(self, specie):
        self.specie = specie
        self.individuals = []
        self.history = []


    def initial_population_data_integrity(self):

        initial_individuals = 0
        for x, y in self.specie._INITIAL_POPULATION_DISTRIBUTION:
            if not isinstance(x, int) or isinstance(x, bool) or not isinstance(y, int) or isinstance(y, bool):
                raise ImportDataIncongruence(
                    "Non integer number of buffalos in initial population distribution"
                )

            if x < 0 or y < 0:
                raise ImportDataIncongruence(
                    "Negative number of buffalos in initial population distribution"
                )

            initial_individuals += x + y

        if self.specie._INITIAL_POPULATION != initial_individuals:
            raise ImportDataIncongruence(
                f"Initial specimens number isn't congruent: population size ({self.specie._INITIAL_POPULATION}) must be consistent with data ({initial_individuals})"
            )


    def specie_initialization(self):

        self.individuals = []

        for age, (male, female) in enumerate(self.specie._INITIAL_POPULATION_DISTRIBUTION):
            self.individuals.extend(
                self.specie(birth_year=STARTING_YEAR - age, gender="M")
                for _ in range(male)
            )
            self.individuals.extend(
                self.specie(birth_year=STARTING_YEAR - age, gender="F")
                for _ in range(female)
            )


    def get_fertile_females(self, current_year):
        
        fertile_females = [female for female in self.individuals if female.is_alive and female.gender == "F" and female.age(current_year) >= self.specie._FERTILITY_BEGINNING]

        return fertile_females


    def reproduce(self, current_year):

        newborns = [
            self.specie(
                birth_year=current_year,
                gender="M" if random.random() < self.specie._MALE_BIRTH_RATIO else "F"
            )
            for _ in range(len(self.get_fertile_females(current_year)))
        ]

        self.individuals.extend(newborns)

        return newborns


    def alive_individuals(self):
        return [individual for individual in self.individuals if individual.is_alive]


    def apply_mortality(self, current_year, rate = None):

        if rate is None:
            rate = self.specie._ANNUAL_DEATH

        alive = self.alive_individuals()

        dead_individuals = random.sample(alive, round(len(alive) * rate))
        
        for dead in dead_individuals:
            dead.death_year = current_year

        return dead_individuals


    def simulate_year(self, current_year):

        newborns = self.reproduce(current_year)

        natural_death = self.apply_mortality(current_year)

        pestilence_death = []
        for year, rate in self.specie._PESTILENCES:
            if year == current_year:
                pestilence_death.extend(self.apply_mortality(current_year, rate))

        self.record_stats(current_year, newborns, natural_death, pestilence_death)                 


    def record_stats(self, current_year, newborns, natural_death, pestilence_death):

        n_birth = len(newborns)
        birth_males = sum([1 for newborn in newborns if newborn.gender == "M"])
        birth_females = n_birth - birth_males
        final_population = self.alive_individuals()
        final_males = 0
        final_females = 0
        for individual in final_population:
            if individual.gender == "M":
                final_males += 1
            else:
                final_females+=1

        self.history.append({
            "year": current_year,
            "fertile_females": n_birth,
            "births_m": birth_males,
            "births_f": birth_females,
            "natural_deaths": len(natural_death),
            "pestilence_deaths": len(pestilence_death),
            "final_population": len(final_population),
            "final_males": final_males,
            "final_females": final_females,
})



def import_pipeline(specie):

    population = Population(specie)
    population.initial_population_data_integrity()
    population.specie_initialization()

    return population


def main():

    try:
        buffalo_population = import_pipeline(Buffalo)
        
        for current_year in range(STARTING_YEAR + 1, STARTING_YEAR + YEARS_OF_SIMULATION + 1):
            buffalo_population.simulate_year(current_year)

        exporter = ReportGenerator(buffalo_population)
        exporter.cli_report()

        chart_generator.plot_population_trend(buffalo_population)

    except SimulationDataError as e:
        traceback.print_exc()
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print("Program stopped by user")
        sys.exit(1)

    except Exception as e:
        traceback.print_exc()
        print(f"Unhandled error: {e}")
        sys.exit(1)
