import random


class BaseEvent:
    name = "BaseEvent"
    chance = 0.1

    def apply(self, ship, inventory=None):
        pass


class MeteorShower(BaseEvent):
    name = "Метеоритний дощ"
    chance = 0.15

    def apply(self, ship, inventory=None):
        dmg = random.randint(8, 25)

        if hasattr(ship, "_apply_damage"):
            ship._apply_damage(dmg)
        else:
            ship.health -= dmg

        print(f"\033[91mПодія! {self.name}: {ship.name} отримав {dmg} пошкоджень!\033[0m")


class EngineOverheat(BaseEvent):
    name = "Перегрів двигуна"
    chance = 0.12

    def apply(self, ship, inventory=None):
        loss = random.randint(6, 18)
        ship.energy = max(0, ship.energy - loss)

        # шанс пошкодження
        if random.random() < 0.3:
            if hasattr(ship, "_apply_damage"):
                ship._apply_damage(5)
            else:
                ship.health -= 5

        print(f"\033[93mПодія! {self.name}: -{loss} енергії у {ship.name}\033[0m")


class NavigationFailure(BaseEvent):
    name = "Збій навігації"
    chance = 0.10

    def apply(self, ship, inventory=None):
        # додаткові витрати палива якщо є інвентар
        if inventory and hasattr(inventory, "consume"):
            extra = random.randint(3, 10)
            inventory.consume("fuel", extra)
            print(f"\033[93mПодія! {self.name}: витрачено {extra} палива\033[0m")
        else:
            print(f"\033[93mПодія! {self.name}: затримка без витрат\033[0m")


class LuckyBreak(BaseEvent):
    name = "Вдала ситуація"
    chance = 0.08

    def apply(self, ship, inventory=None):
        gain = random.randint(5, 15)
        ship.energy = min(100, ship.energy + gain)
        print(f"\033[92mПодія! {self.name}: +{gain} енергії для {ship.name}\033[0m")


class Event:
    EVENTS = [
        MeteorShower(),
        EngineOverheat(),
        NavigationFailure(),
        LuckyBreak()
    ]

    @staticmethod
    def random_event(ship, inventory=None):
        """
        Викликається з SpacePort.
        Повертає True, якщо подія відбулась.
        """
        roll = random.random()
        cumulative = 0.0

        for event in Event.EVENTS:
            cumulative += event.chance
            if roll < cumulative:
                event.apply(ship, inventory)
                return True

        return False
