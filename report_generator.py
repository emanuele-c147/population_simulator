class ReportGenerator:

    questions = [
        "numero di esemplari finali",
        "il numero di soggetti è cresciuto o diminuito?",
        "in che anno ci sono state le maggiori nascite?",
        "che evento ha provocato più morti?",
        "ci sono più maschi o più femmine alla fine?",
        "l'età riproduttiva influenza la crescita della popolazione? se la fertilità è a 5 anni cosa succede?",
        "se si verificasse una seconda epidemia (-20% della popolazione) cosa cambierebbe alla fine?",
        "tabella contenente per ogni anno le femmine fertili, le nascite di esemplari maschi e femmine",
        "tabella delle mortalità per ogni anno simulato mostrando il numero di morti naturali e per malattia"
    ]

    def __init__(self, population):
        self.population = population

    def _answers(self):

        response = []
        history = self.population.history.copy()

        response.append(history[-1]["final_population"])

        if history[-1]["final_population"] < self.population.specie._INITIAL_POPULATION:
            response.append("Diminuito")
        elif history[-1]["final_population"] > self.population.specie._INITIAL_POPULATION:
            response.append("Aumentato")
        else:
            response.append("Non è cambiato")

        most_births_year = max(history, key=lambda item: item["fertile_females"])
        response.append(most_births_year["year"])

        worst_year = max(history, key=lambda item: item["natural_deaths"] + item["pestilence_deaths"])
        response.append(
            f"{worst_year["year"]} con {worst_year["natural_deaths"]} morti naturali e {worst_year["pestilence_deaths"]} morti di pestilenze"
        )

        if (history[-1]["final_males"] > history[-1]["final_females"]):
            response.append("Ci sono più esemplari maschili")
        elif (history[-1]["final_males"] < history[-1]["final_females"]):
            response.append("Ci sono più esemplari femminili")
        else:
            response.append("I due sessi sono presenti in eguale misura")

        response.append(
            "Ovviamente cambiare l'età riproduttiva cambia lo sviluppo della popolazione, per verificare i cambiamenti basta modificare la proprietà di classe della fertilità, eseguire nuovamente il test e confrontare le differenze tra le due simulazioni"
        )

        response.append(
            "La popolazione diminuirebbe, per verificare i cambiamenti basta modificare la proprietà di classe con il record delle pestilenze, eseguire nuovamente il test e confrontare le differenze tra le due simulazioni"
        )

        keys = ["year", "fertile_females", "births_m", "births_f"]
        response.append(self.create_table(keys, history))

        keys = ["year", "natural_deaths", "pestilence_deaths"]
        response.append(self.create_table(keys, history))

        return response


    def create_table(self, keys, data):

        header = []
        decorator = []
        rows = []

        cell_formatter = lambda payload, space : f"{str(payload)}{" " * (space - len(str(payload)) + 1)}"

        for key in keys:
            space =  max(len(key), max((len(str(x.get(key, ""))) for x in data), default=0))
            header.append(cell_formatter(key, space))
            decorator.append(f"{"-" * (space + 1)}")
            for row in range(len(data)):
                if row > len(rows) - 1:
                    rows.append([cell_formatter(data[row][key], space)])
                else:
                    rows[row].append(cell_formatter(data[row][key], space))

        table = []
        table.append("| " + " | ".join(header) + " |")
        table.append("| " + " | ".join(decorator) + " |")
        table.extend(["| " + " | ".join(row) + " |" for row in rows])

        return "\n".join(table)


    def cli_report(self):

        answers = self._answers()

        for idx, question in enumerate(self.questions):
            print(f"{idx + 1}.{question}")
            print(f"{answers[idx]}\n")
