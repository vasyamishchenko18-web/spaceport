import random


class Cargo:
    TYPES = ["normal", "fragile", "dangerous"]

    def __init__(self, name, weight, cargo_type=None, value=None):
        self.name = name
        self.weight = weight
        self.type = cargo_type or random.choice(Cargo.TYPES)

        # умовна "цінність" вантажу
        self.value = value if value is not None else random.randint(10, 100)

        # стан вантажу
        self.damaged = False

    def can_be_loaded_on(self, ship):
        """
        Перевірка сумісності вантажу з кораблем.
        """
        # небезпечний вантаж — не на пасажирські кораблі
        if self.type == "dangerous" and "pass" in ship.type.lower():
            return False
        return True

    def damage_chance(self, risk=1):
        """
        Ймовірність пошкодження залежно від типу та ризику місії.
        """
        base = 0.05
        if self.type == "fragile":
            base += 0.25
        if self.type == "dangerous":
            base += 0.10
        base += 0.05 * risk
        return min(0.8, base)

    def apply_risk(self, risk=1):
        """
        Викликається після місії / події.
        """
        if self.damaged:
            return False

        if random.random() < self.damage_chance(risk):
            self.damaged = True
            return True
        return False

    def get_effective_value(self):
        """
        Пошкоджений вантаж дешевший.
        """
        if self.damaged:
            return int(self.value * 0.4)
        return self.value

    def to_dict(self):
        return {
            "name": self.name,
            "weight": self.weight,
            "type": self.type,
            "value": self.value,
            "damaged": self.damaged
        }

    def __str__(self):
        state = "пошкоджений" if self.damaged else "цілий"
        return f"{self.name} ({self.type}, {self.weight}kg, {state})"
