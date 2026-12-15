class ReportGenerator:

    questions = [
        "numero di esemplari finali",
        "il numero di soggetti è cresciuto o diminuito?",
        "in che anno ci sono state le maggiori nascite?",
        "che evento ha provocato più morti?",
        "ci sono più maschi o più femmine alla fine?",
        "l'età riproduttiva influenza la crescita della popolazione? se la fertilità è a 5 anni cosa succede?",
        "se si verificasse una seconda epidemia (-20% della popolazione) cosa cambierebbe alla fine?",
        "tabella contenente per ogni anno la popolazione totale, gli esemplari maschi e femmine",
        "tabella contenente per ogni anno le femmine fertili, le nascite di esemplari maschi e femmine",
        "tabella delle mortalità per ogni anno simulato mostrando il numero di morti naturali e per malattia"
    ]

    def __init__(self, normal_population, late_population, epidemy_population):
        self.normal_population = normal_population
        self.late_population = late_population
        self.epidemy_population = epidemy_population

    def _answers(self):

        response = []
        history = self.normal_population.history.copy()

        response.append(history[-1]["final_population"])

        if history[-1]["final_population"] < self.normal_population.initial_population:
            response.append("Diminuito")
        elif history[-1]["final_population"] > self.normal_population.initial_population:
            response.append("Aumentato")
        else:
            response.append("Non è cambiato")

        most_births_year = max(history, key=lambda item: item["births_m"] + item["births_f"])
        response.append(most_births_year["year"])

        worst_event = max(history, key=lambda item: item["pestilence_deaths"])
        response.append(
            f"L'evento peggiore è stata la pestilenza dell'anno {worst_event["year"]} con {worst_event["pestilence_deaths"]} morti"
        )

        if (history[-1]["final_males"] > history[-1]["final_females"]):
            response.append("Ci sono più esemplari maschili")
        elif (history[-1]["final_males"] < history[-1]["final_females"]):
            response.append("Ci sono più esemplari femminili")
        else:
            response.append("I due sessi sono presenti in eguale misura")

        response.append(
            f"Cambiare l'età riproduttiva cambia lo sviluppo della popolazione, in particolare passando cambiando la fertilità da {self.normal_population.specie._FERTILITY_BEGINNING} a {self.late_population.specie._FERTILITY_BEGINNING} la popolazione finale passa da {history[-1]["final_population"]} a {self.late_population.history[-1]["final_population"]} individui, circa il {round((self.late_population.history[-1]["final_population"] - history[-1]["final_population"]) * 100 / history[-1]["final_population"])}%"
        )

        response.append(
            f"In presenza di una seconda epidemia, la popolazione diminuirebbe da {history[-1]["final_population"]} a {self.epidemy_population.history[-1]["final_population"]} individui, circa il {round((self.epidemy_population.history[-1]["final_population"] - history[-1]["final_population"]) * 100 / history[-1]["final_population"])}%"
        )

        keys = ["year", "final_males", "final_females", "final_population"]
        data = {key: [record[key] for record in history] for key in keys}
        response.append(self.create_table(data))

        keys = ["year", "fertile_females", "births_m", "births_f"]
        data = {key: [record[key] for record in history] for key in keys}
        response.append(self.create_table(data))

        keys = ["year", "natural_deaths", "pestilence_deaths"]
        data = {key: [record[key] for record in history] for key in keys}
        data["total_deaths"] = [record["natural_deaths"] + record["pestilence_deaths"] for record in history]
        response.append(self.create_table(data))

        return response


    def create_table(self, data):

        header = []
        decorator = []
        rows = []

        cell_formatter = lambda payload, space : f"{str(payload)}{" " * (space - len(str(payload)) + 1)}"

        for title, values in data.items():
            space =  max(len(title), max((len(str(value)) for value in values), default=0))
            header.append(cell_formatter(title, space))
            decorator.append(f"{"-" * (space + 1)}")
            for row, value in enumerate(values):
                if row > len(rows) - 1:
                    rows.append([cell_formatter(value, space)])
                else:
                    rows[row].append(cell_formatter(value, space))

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
