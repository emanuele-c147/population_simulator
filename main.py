YEARS_OF_SIMULATION = 10
STARTING_YEAR = 0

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
