class FuelStation:
    def __init__(self, inventory):
        self.inventory = inventory

    def refuel(self, ship):
        needed = 100 - ship.energy
        if self.inventory.has("fuel", needed):
            self.inventory.consume("fuel", needed)
            ship.energy = 100
            print(f"{ship.name} заправлено {needed} одиниць палива")
        else:
            print(f"Недостатньо палива для {ship.name}")
