import random
from ship import Ship
from cargo import Cargo
from passenger import Passenger


class RandomGenerator:
    def __init__(self, spaceport):
        self.spaceport = spaceport

    def _rand_name(self):
        prefixes = ["Aur", "Neo", "Star", "Titan", "Nova", "Orion", "Zen"]
        return f"{random.choice(prefixes)}-{random.randint(100, 999)}"

    def _ship_template(self, ship_type):
        """
        Повертає базові параметри для типу корабля:
        crew_range, стартова енергія/health.
        """
        ship_type_l = ship_type.lower()
        if "cargo" in ship_type_l:
            return (5, 12), (70, 100), (75, 100)
        if "pass" in ship_type_l:
            return (3, 9), (80, 100), (80, 100)
        # explorer
        return (2, 10), (60, 100), (70, 100)

    def _maybe_apply_arrival_issue(self, ship):
        """
        Нелінійність/рандом: корабель може прилетіти з проблемами або бонусами.
        """
        roll = random.random()

        # 12% — аварійне прибуття (пошкоджений)
        if roll < 0.12:
            dmg = random.randint(10, 35)
            ship.health = max(0, ship.health - dmg)
            if hasattr(ship, "status") and hasattr(ship, "STATUS_DAMAGED") and ship.health < 40:
                ship.status = ship.STATUS_DAMAGED
            print(f"\033[91mАварійне прибуття! {ship.name} вже пошкоджений (-{dmg} health)\033[0m")
            return "damaged"

        # 12% — проблеми з енергією
        if roll < 0.24:
            loss = random.randint(15, 45)
            ship.energy = max(0, ship.energy - loss)
            print(f"\033[93mПроблема при прибутті! {ship.name} з низькою енергією (-{loss})\033[0m")
            return "low_energy"

        # 8% — VIP прибуття (бонуси)
        if roll < 0.32:
            gain = random.randint(5, 15)
            ship.energy = min(100, ship.energy + gain)
            print(f"\033[92mVIP прибуття! {ship.name} отримав бонус +{gain} енергії\033[0m")
            return "vip"

        return "normal"

    # Старий метод для створення одного корабля
    def generate_ship(self):
        ship_type = random.choice(["Cargo", "Passenger", "Explorer"])

        crew_range, energy_range, health_range = self._ship_template(ship_type)
        name = self._rand_name()
        crew_count = random.randint(*crew_range)

        ship = Ship(name, ship_type, crew_count)
        ship.energy = random.randint(*energy_range)
        ship.health = random.randint(*health_range)

        arrival_tag = self._maybe_apply_arrival_issue(ship)

        # ---- Вантаж ----
        # Cargo кораблі — більше вантажу, Passenger — менше
        cargo_batches = random.randint(2, 5) if ship_type.lower().startswith("cargo") else random.randint(0, 2)
        for _ in range(cargo_batches):
            cargo_name = f"Cargo-{random.randint(1, 200)}"
            cargo_weight = random.randint(5, 60)

            # інколи "особливий вантаж" важчий
            if random.random() < 0.15:
                cargo_weight += random.randint(20, 60)
                cargo_name = f"Special-{cargo_name}"

            try:
                ship.add_cargo(Cargo(cargo_name, cargo_weight))
            except Exception:
                # якщо Cargo має інший конструктор — не ламаємо генератор
                pass

        # ---- Пасажири ----
        passenger_count = 0
        if ship_type.lower().startswith("passenger"):
            passenger_count = random.randint(3, 10)
        elif ship_type.lower().startswith("explorer"):
            passenger_count = random.randint(0, 3)

        for _ in range(passenger_count):
            passenger_name = f"Passenger-{random.randint(1, 300)}"
            try:
                ship.add_passenger(Passenger(passenger_name))
            except Exception:
                pass

        # Додаємо в порт (через метод порту, якщо є)
        if hasattr(self.spaceport, "add_ship"):
            self.spaceport.add_ship(ship)
        else:
            dock = self.spaceport.assign_dock(ship)
            if dock:
                self.spaceport.ships.append(ship)
            else:
                # якщо нема черги — хоча б повідомимо
                print(f"Немає вільних доків для {name}")

        # Трохи логіки/історії
        if arrival_tag == "damaged":
            # шанс одразу попросити ремонт (створює “процес”)
            if hasattr(self.spaceport, "repair_ship") and random.random() < 0.4:
                print(f"\033[93mПорт пропонує ремонт для {ship.name}...\033[0m")
                self.spaceport.repair_ship(ship, severity=15)

        return ship

    # Новий метод для створення кількох кораблів одночасно
    def generate_ships(self, count=2):
        created = []
        for _ in range(max(1, int(count))):
            created.append(self.generate_ship())
        return created

    def generate_arrival_scenario(self):
        """
        Додатковий метод (не обовʼязково використовувати в main),
        але це прямо "більше логіки".
        """
        print("\n\033[94m=== Сценарій прибуття ===\033[0m")
        scenario = random.choice(["storm", "rush_hour", "calm"])
        if scenario == "storm":
            print("\033[91mСонячна буря! Частина кораблів прибуває з пошкодженнями.\033[0m")
            return self.generate_ships(random.randint(2, 4))
        if scenario == "rush_hour":
            print("\033[93mГодина пік! Прибуває багато кораблів.\033[0m")
            return self.generate_ships(random.randint(4, 7))
        print("\033[92mСпокійний день. Прибуває 1-2 кораблі.\033[0m")
        return self.generate_ships(random.randint(1, 2))
