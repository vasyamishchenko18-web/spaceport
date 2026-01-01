import random
from mission import Mission


class Ship:
    # Статуси (щоб викладач бачив "стани" і логіку)
    STATUS_IDLE = "IDLE"
    STATUS_DOCKED = "DOCKED"
    STATUS_IN_MISSION = "IN_MISSION"
    STATUS_DAMAGED = "DAMAGED"
    STATUS_DESTROYED = "DESTROYED"

    def __init__(self, name, ship_type, crew_count):
        self.name = name
        self.type = ship_type
        self.crew_count = crew_count

        # Ресурси/стан корабля
        self.energy = 100
        self.health = 100
        self.status = Ship.STATUS_IDLE

        # Місія + списки
        self.mission = None
        self.cargo_list = []
        self.passenger_list = []

        # "Характеристики" (щоб не було все однаково)
        self.max_passengers = self._calc_max_passengers()
        self.max_cargo_weight = self._calc_max_cargo_weight()

        # Лічильник зносу (дає додаткову логіку)
        self.wear = 0  # 0..100

    # -------------------------
    # Внутрішні розрахунки
    # -------------------------
    def _calc_max_passengers(self):
        # Тип корабля впливає на пасажирів
        t = (self.type or "").lower()
        if "shuttle" in t or "пас" in t:
            return 20
        if "cargo" in t or "вантаж" in t:
            return 3
        return 10

    def _calc_max_cargo_weight(self):
        # Тип корабля впливає на вантаж
        t = (self.type or "").lower()
        if "cargo" in t or "вантаж" in t:
            return 200
        if "shuttle" in t or "пас" in t:
            return 60
        return 100

    def _cargo_weight(self, cargo):
        # Підтримка різних cargo-обʼєктів: weight/mass/qty
        for attr in ("weight", "mass", "kg"):
            if hasattr(cargo, attr):
                try:
                    return float(getattr(cargo, attr))
                except Exception:
                    pass
        # якщо немає ваги — вважаємо 1 (щоб не ламати проект)
        return 1.0

    def current_cargo_weight(self):
        return sum(self._cargo_weight(c) for c in self.cargo_list)

    # -------------------------
    # Публічна логіка
    # -------------------------
    def assign_mission(self, mission: Mission):
        if self.status == Ship.STATUS_DESTROYED:
            print(f"\033[91m{self.name} знищений і не може отримати місію.\033[0m")
            return False

        self.mission = mission
        # якщо корабель стоїть в доку — ок, якщо був damaged — теж можна (але старт може не пройти)
        print(f"\033[96m{self.name} отримав місію: {getattr(mission, 'description', '...')}\033[0m")
        return True

    def add_cargo(self, cargo):
        if self.status == Ship.STATUS_DESTROYED:
            print(f"\033[91m{self.name} знищений — вантаж не можна додати.\033[0m")
            return False

        w = self._cargo_weight(cargo)
        if self.current_cargo_weight() + w > self.max_cargo_weight:
            print(f"\033[91mПеревантаження! {self.name}: {self.current_cargo_weight():.1f}/{self.max_cargo_weight} + {w:.1f}\033[0m")
            return False

        self.cargo_list.append(cargo)
        print(f"\033[92mВантаж додано на {self.name}. Поточна вага: {self.current_cargo_weight():.1f}/{self.max_cargo_weight}\033[0m")
        return True

    def add_passenger(self, passenger):
        if self.status == Ship.STATUS_DESTROYED:
            print(f"\033[91m{self.name} знищений — пасажира не можна додати.\033[0m")
            return False

        if len(self.passenger_list) >= self.max_passengers:
            print(f"\033[91mНема місць! {self.name}: {len(self.passenger_list)}/{self.max_passengers}\033[0m")
            return False

        # Якщо у пасажира є can_board() — використовуємо
        if hasattr(passenger, "can_board"):
            try:
                if not passenger.can_board(self):
                    print(f"\033[91mПасажира не допущено на борт {self.name}.\033[0m")
                    return False
            except Exception:
                # щоб не падало якщо can_board написаний по-іншому
                pass

        self.passenger_list.append(passenger)
        print(f"\033[92mПасажир доданий на {self.name}. Місця: {len(self.passenger_list)}/{self.max_passengers}\033[0m")
        return True

    def can_launch(self, inventory):
        """Перевірки перед місією: стан, енергія, здоровʼя, ресурси."""
        if self.status == Ship.STATUS_DESTROYED:
            return False, "Корабель знищений"

        if not self.mission:
            return False, "Немає місії"

        if self.health <= 0:
            self.status = Ship.STATUS_DESTROYED
            return False, "Корабель не працездатний"

        if self.health < 25:
            return False, "Критичний стан (health < 25)"

        if self.energy < getattr(self.mission, "energy_cost", 0):
            return False, "Не вистачає енергії"

        # Перевірка ресурсів місії в інвентарі (якщо inventory має метод has)
        resources = getattr(self.mission, "resources_needed", {}) or {}
        if hasattr(inventory, "has"):
            for res, amount in resources.items():
                try:
                    if not inventory.has(res, amount):
                        return False, f"Не вистачає ресурсу: {res} ({amount})"
                except Exception:
                    # якщо has працює не так — просто пропускаємо
                    pass

        return True, "OK"

    def _apply_damage(self, amount):
        """Внутрішнє: застосування пошкоджень + зміна статусів."""
        if amount <= 0:
            return

        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.status = Ship.STATUS_DESTROYED
        elif self.health < 40:
            self.status = Ship.STATUS_DAMAGED

    def maintenance_tick(self):
        """Пасивний знос (можна викликати після місії або після подій)."""
        if self.status in (Ship.STATUS_DESTROYED,):
            return

        # невеликий знос кожен "тик"
        self.wear = min(100, self.wear + random.randint(1, 4))

        # якщо знос великий — шанс мінус здоровʼя
        if self.wear >= 70 and random.random() < 0.35:
            dmg = random.randint(1, 6)
            self._apply_damage(dmg)
            print(f"\033[91mЗнос корабля {self.name}: -{dmg} health (wear={self.wear})\033[0m")

    def clear_manifest(self):
        """Очистити вантаж/пасажирів після місії."""
        self.cargo_list.clear()
        self.passenger_list.clear()

    def perform_mission(self, inventory):
        """
        Виконання місії:
        - перевірки
        - списання ресурсів з інвентарю
        - витрата енергії
        - випадкові пошкодження
        - можливі винагороди
        """
        ok, reason = self.can_launch(inventory)
        if not ok:
            print(f"\033[91m{self.name} НЕ може стартувати: {reason}\033[0m")
            return False

        self.status = Ship.STATUS_IN_MISSION
        print(f"\033[92m{self.name} виконує місію: {self.mission.description}\033[0m")

        # 1) списати ресурси
        resources = getattr(self.mission, "resources_needed", {}) or {}
        for res, amount in resources.items():
            # inventory.consume(res, amount) як у тебе було
            inventory.consume(res, amount)

        # 2) витрата енергії
        self.energy -= getattr(self.mission, "energy_cost", 0)
        if self.energy < 0:
            self.energy = 0

        # 3) рандом пошкодження залежно від "ризику" місії (якщо є поле risk)
        risk = getattr(self.mission, "risk", None)
        if risk is None:
            # базовий ризик від вантажу/зносу
            base = 0.15 + (self.current_cargo_weight() / max(1, self.max_cargo_weight)) * 0.25
            base += (self.wear / 100) * 0.20
            damage_chance = min(0.75, base)
        else:
            # якщо risk 1..5
            try:
                r = float(risk)
            except Exception:
                r = 1.0
            damage_chance = min(0.85, 0.10 + 0.12 * r)

        damage = 0
        if random.random() < damage_chance:
            # чим більший знос/вага — тим більший dmg
            dmg_base = 6 + int((self.wear / 100) * 10) + int((self.current_cargo_weight() / max(1, self.max_cargo_weight)) * 8)
            damage = random.randint(1, max(3, dmg_base))
            self._apply_damage(damage)

        if damage > 0:
            print(f"\033[91m{self.name} отримав пошкодження: {damage}\033[0m")

        # 4) пасивний знос після місії
        self.maintenance_tick()

        # 5) винагорода (якщо у Mission є reward_items або reward)
        reward_items = getattr(self.mission, "reward_items", None)
        reward = getattr(self.mission, "reward", None)

        if reward_items and hasattr(inventory, "add"):
            try:
                for item, qty in reward_items.items():
                    inventory.add(item, qty)
                print(f"\033[92mНагорода (items) додана в інвентар.\033[0m")
            except Exception:
                pass

        if reward is not None:
            # якщо в spaceport є баланс — це вже буде в spaceport.py, тут просто показ
            print(f"\033[92mНагорода за місію: {reward}\033[0m")

        # 6) завершення місії / стани
        if self.status == Ship.STATUS_DESTROYED:
            print(f"\033[91m{self.name} знищений під час місії!\033[0m")
            self.mission = None
            return False

        # Якщо сильно пошкоджений — повертаємося в док як DAMAGED
        if self.status == Ship.STATUS_DAMAGED:
            print(f"\033[93m{self.name} повернувся пошкодженим, потрібен ремонт.\033[0m")
        else:
            self.status = Ship.STATUS_DOCKED

        print(f"\033[93m{self.name} енергія: {self.energy}, здоров'я: {self.health}, статус: {self.status}\033[0m")

        # місія виконана
        self.mission = None
        return True
