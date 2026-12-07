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


    @property
    def code(self):
        return f"{self.id}-{self.birth_year}-{self.gender}"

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
