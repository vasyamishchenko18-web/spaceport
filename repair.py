class RepairStation:
    def __init__(self, inventory):
        self.inventory = inventory

    def repair(self, ship):
        needed_parts = 100 - ship.health
        if self.inventory.has("parts", needed_parts):
            self.inventory.consume("parts", needed_parts)
            ship.health = 100
            print(f"{ship.name} відремонтовано на {needed_parts} одиниць")
        else:
            print(f"Недостатньо запчастин для ремонту {ship.name}")
