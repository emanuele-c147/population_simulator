import sys
import math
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


    def __init__(self, id, birth_year, gender):
        self.id = id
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
        return f"{type(self).__name__}(id={self.id!r}, gender={self.gender!r}, birth_year={self.birth_year!r})"


    def age(self, current_year):
        return current_year - self.birth_year



class LateFertilityBuffalo(Buffalo):
    _FERTILITY_BEGINNING = 5



class SecondPlagueBuffalo(Buffalo):
    _PESTILENCES = Buffalo._PESTILENCES + [(9, 0.2)]



def check_number(name, value, types, type_label=None, minimum=None, maximum=None, idx=None):
    if minimum is None and maximum is None:
        raise ValueError("At least one of minimum or maximum is required")

    where = f" at index {idx}" if idx is not None else ""

    if type_label is None:
        type_label = types.__name__ if isinstance(types, type) else " or ".join(t.__name__ for t in types)

    if not isinstance(value, types) or isinstance(value, bool):
        raise ImportDataIncongruence(
            f"{name}{where} must be of type {type_label}, got {value!r} ({type(value).__name__})"
        )

    if isinstance(value, float) and math.isnan(value):
        raise ImportDataIncongruence(f"{name}{where} must not be NaN")

    if (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
        if minimum is None:
            expected = f"<= {maximum}"
        elif maximum is None:
            expected = f">= {minimum}"
        else:
            expected = f"between {minimum} and {maximum}"
        raise ImportDataIncongruence(f"{name}{where} must be {expected}, got {value!r}")



class Population:

    def __init__(self, specie, seed=None, deterministic=False):
        self.specie = specie
        self.individuals = []
        self.history = []
        self._next_id = 0
        self.rng = random.Random(seed)
        self.initial_record = None
        self.deterministic = deterministic


    @property
    def initial_population(self):
        return sum(a + b for a, b in self.specie._INITIAL_POPULATION_DISTRIBUTION)


    def validate_data(self):

        for idx, (x, y) in enumerate(self.specie._INITIAL_POPULATION_DISTRIBUTION):

            check_number(
                name = "Male individuals number",
                value = x,
                types = int,
                minimum = 0,
                idx = idx
            )

            check_number(
                name = "Female individuals number",
                value = y,
                types = int,
                minimum = 0,
                idx = idx
            )

        check_number(
            name = "Annual death",
            value = self.specie._ANNUAL_DEATH,
            types = (float, int),
            minimum = 0,
            maximum = 1,
        )

        check_number(
            name = "Fertility start",
            value = self.specie._FERTILITY_BEGINNING,
            types = int,
            minimum = 0,
        )

        check_number(
            name = "Male birth ratio",
            value = self.specie._MALE_BIRTH_RATIO,
            types = (float, int),
            minimum = 0,
            maximum = 1,
        )

        for idx, (year, rate) in enumerate(self.specie._PESTILENCES):

            check_number(
                name = "Year of pestilence",
                value = year,
                types = int,
                minimum = STARTING_YEAR + 1,
                maximum = STARTING_YEAR + YEARS_OF_SIMULATION,
                idx = idx
            )

            check_number(
                name = "Pestilence death rate",
                value = rate,
                types = (float, int),
                minimum = 0,
                maximum = 1,
                idx = idx
            )


    def _new_individual(self, birth_year, gender):

        individual = self.specie(
            id = self._next_id,
            birth_year = birth_year,
            gender = gender
        )

        self._next_id += 1

        return individual


    def specie_initialization(self):

        self.individuals = []

        for age, (male, female) in enumerate(self.specie._INITIAL_POPULATION_DISTRIBUTION):
            self.individuals.extend(
                self._new_individual(STARTING_YEAR + 1 - age, "M") # the initial table describes the herd at the start of year 1
                for _ in range(male)
            )
            self.individuals.extend(
                self._new_individual(STARTING_YEAR + 1 - age, "F") # the initial table describes the herd at the start of year 1
                for _ in range(female)
            )

        self.initial_record = {
            "year": STARTING_YEAR,
            "final_population": len(self.individuals),
            "final_males": sum(1 for i in self.individuals if i.gender == "M"),
            "final_females": sum(1 for i in self.individuals if i.gender == "F"),
        }


    def get_fertile_females(self, current_year):
        
        fertile_females = [female for female in self.individuals if female.is_alive and female.gender == "F" and female.age(current_year) >= self.specie._FERTILITY_BEGINNING]

        return fertile_females


    def reproduce(self, current_year):

        n = len(self.get_fertile_females(current_year))

        if self.deterministic:
            males = n // 2
            if n % 2 != 0 and current_year % 2 == 0:
                males += 1
            genders = ["M"] * males + ["F"] * (n - males)

        else:
            genders = [
                "M" if self.rng.random() < self.specie._MALE_BIRTH_RATIO else "F"
                for _ in range(n)
            ]

        newborns = [self._new_individual(current_year, g) for g in genders]
        self.individuals.extend(newborns)

        return newborns


    def alive_individuals(self):
        return [individual for individual in self.individuals if individual.is_alive]


    def _proportional_victims(self, alive, total):

        groups = {}
        for individual in alive:
            groups.setdefault((individual.birth_year, individual.gender), []).append(individual)

        keys = sorted(groups)
        quotas = {k: len(groups[k]) * total / len(alive) for k in keys}
        deaths = {k: int(quotas[k]) for k in keys}

        missing = total - sum(deaths.values())
        for k in sorted(keys, key=lambda k: quotas[k] - deaths[k], reverse=True)[:missing]:
            deaths[k] += 1

        victims = []
        for k in keys:
            victims.extend(groups[k][:deaths[k]])
        return victims


    def apply_mortality(self, current_year, rate = None):

        if rate is None:
            rate = self.specie._ANNUAL_DEATH

        alive = self.alive_individuals()
        total = round(len(alive) * rate)

        if self.deterministic and alive:
            dead_individuals = self._proportional_victims(alive, total)
        
        else:
            dead_individuals = self.rng.sample(alive, total)
        
        for dead in dead_individuals:
            dead.death_year = current_year

        return dead_individuals


    def simulate_year(self, current_year):

        fertile_females = len(self.get_fertile_females(current_year))

        newborns = self.reproduce(current_year)

        natural_death = self.apply_mortality(current_year)

        pestilence_death = []
        for year, rate in self.specie._PESTILENCES:
            if year == current_year:
                pestilence_death.extend(self.apply_mortality(current_year, rate))

        self.record_stats(current_year, fertile_females, newborns, natural_death, pestilence_death)


    def record_stats(self, current_year, fertile_females, newborns, natural_death, pestilence_death):

        birth_males = sum([1 for newborn in newborns if newborn.gender == "M"])
        birth_females = len(newborns) - birth_males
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
            "fertile_females": fertile_females,
            "births_m": birth_males,
            "births_f": birth_females,
            "natural_deaths": len(natural_death),
            "pestilence_deaths": len(pestilence_death),
            "final_population": len(final_population),
            "final_males": final_males,
            "final_females": final_females,
        })



def import_pipeline(specie, seed=None, deterministic=False):

    population = Population(specie, seed, deterministic)
    population.validate_data()
    population.specie_initialization()

    return population


def main():

    try:
        normal_buffalo_population = import_pipeline(Buffalo, seed=1)
        late_fertility_buffalo_population = import_pipeline(LateFertilityBuffalo, seed=1)
        double_epidemy_buffalo_population = import_pipeline(SecondPlagueBuffalo, seed=1)
        
        for current_year in range(STARTING_YEAR + 1, STARTING_YEAR + YEARS_OF_SIMULATION + 1):
            normal_buffalo_population.simulate_year(current_year)
            late_fertility_buffalo_population.simulate_year(current_year)
            double_epidemy_buffalo_population.simulate_year(current_year)

        exporter = ReportGenerator(
            normal_buffalo_population,
            late_fertility_buffalo_population,
            double_epidemy_buffalo_population
        )
        exporter.cli_report()

        chart_generator.plot_population_trend(normal_buffalo_population)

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
