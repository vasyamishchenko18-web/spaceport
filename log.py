class Log:
    def __init__(self):
        self.entries = []

    def record(self, ship):
        self.entries.append(f"{ship.name}: місія '{ship.mission.description}' завершена")

    def show(self):
        print("=== Журнал подій ===")
        for entry in self.entries:
            print(entry)
