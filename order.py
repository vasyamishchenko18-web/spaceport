class Order:
    def __init__(self, ship):
        self.ship_name = ship.name
        self.mission = ship.mission

    def show(self):
        print(f"Order для {self.ship_name} — місія: {self.mission.description}")
