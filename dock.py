class Dock:
    def __init__(self, dock_id):
        self.id = dock_id
        self.ship = None

    def is_free(self):
        return self.ship is None

    def occupy(self, ship):
        self.ship = ship
        print(f"Корабель {ship.name} зашвартовано до дока {self.id}")

    def release(self):
        print(f"Корабель {self.ship.name} залишив док {self.id}")
        self.ship = None

    def __str__(self):
        if self.ship:
            return f"Dock {self.id}: {self.ship.name}"
        else:
            return f"Dock {self.id}: вільно"
