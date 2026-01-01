import json
import random

from ship import Ship
from dock import Dock
from inventory import Inventory
from fuel import FuelStation
from repair import RepairStation
from mission import Mission
from log import Log
from order import Order
from event import Event


class SpacePort:
    def __init__(self):
        self.docks = [Dock(i) for i in range(1, 6)]
        self.inventory = Inventory()
        self.fuel_station = FuelStation(self.inventory)
        self.repair_station = RepairStation(self.inventory)
        self.log = Log()

        self.ships = []
        self.orders = []

        # "Економіка" — додає логіки на захисті
        self.balance = 300  # умовні кредити
        self.day = 1

        # черга на док, якщо все зайнято
        self.dock_queue = []

    # -------------------------
    # Helpers (safe calls)
    # -------------------------
    def _safe_log(self, ship, note=""):
        """Log.record(ship) якщо є, або просто print."""
        try:
            if hasattr(self.log, "record"):
                self.log.record(ship)
            elif hasattr(self.log, "add"):
                self.log.add(ship)
        except Exception:
            pass

        if note:
            print(f"\033[90m[LOG] {note}\033[0m")

    def _charge(self, amount, reason=""):
        """Списати кредити (штраф/послуги)."""
        amount = int(amount)
        self.balance -= amount
        if self.balance < 0:
            self.balance = 0
        if reason:
            print(f"\033[91m- {amount} credits ({reason})\033[0m")

    def _earn(self, amount, reason=""):
        """Додати кредити (нагорода)."""
        amount = int(amount)
        self.balance += amount
        if reason:
            print(f"\033[92m+ {amount} credits ({reason})\033[0m")

    # -------------------------
    # Status / UI
    # -------------------------
    def show_status(self):
        print("\n=== Стан порту ===")
        print(f"День: {self.day} | Баланс: {self.balance} credits")
        print("Доки:")
        for dock in self.docks:
            print(f"  {dock}")
        if self.dock_queue:
            print(f"Черга на док: {[s.name for s in self.dock_queue]}")
        print("Ресурси:")
        self.inventory.show()
        if hasattr(self.inventory, "audit"):
            self.inventory.audit(low_level=60)
        print(f"Кораблів у порту: {len(self.ships)}\n")

    # -------------------------
    # Docking logic
    # -------------------------
    def assign_dock(self, ship):
        """
        Спроба пришвартувати корабель.
        Якщо доків нема — у чергу.
        """
        for dock in self.docks:
            try:
                if dock.is_free():
                    dock.occupy(ship)
                    # якщо ship має статус — поставимо DOCKED
                    if hasattr(ship, "status") and hasattr(ship, "STATUS_DOCKED"):
                        ship.status = ship.STATUS_DOCKED
                    return dock
            except Exception:
                continue

        # всі зайняті — в чергу
        if ship not in self.dock_queue:
            self.dock_queue.append(ship)
        return None

    def release_dock_of(self, ship):
        """Звільнити док, де стоїть ship, і посадити когось з черги."""
        released = False
        for dock in self.docks:
            # Dock може зберігати ship як dock.ship або dock.occupied_by — перевіримо кілька варіантів
            dock_ship = getattr(dock, "ship", None)
            if dock_ship is None:
                dock_ship = getattr(dock, "occupied_by", None)

            if dock_ship == ship:
                try:
                    if hasattr(dock, "release"):
                        dock.release()
                    elif hasattr(dock, "free"):
                        dock.free()
                    else:
                        # fallback: пробуємо просто занулити
                        if hasattr(dock, "ship"):
                            dock.ship = None
                        if hasattr(dock, "occupied_by"):
                            dock.occupied_by = None
                    released = True
                except Exception:
                    released = True

        if released and self.dock_queue:
            next_ship = self.dock_queue.pop(0)
            self.assign_dock(next_ship)

        return released

    # -------------------------
    # Ships management
    # -------------------------
    def add_ship(self, ship: Ship):
        """Додати корабель у порт і спробувати поставити в док."""
        self.ships.append(ship)
        dock = self.assign_dock(ship)
        if dock:
            print(f"\033[92m{ship.name} пришвартовано в док {getattr(dock, 'dock_id', getattr(dock, 'id', '?'))}\033[0m")
        else:
            print(f"\033[93m{ship.name} додано в чергу на док (всі зайняті)\033[0m")

    def find_ship(self, name):
        for s in self.ships:
            if s.name.lower() == name.lower():
                return s
        return None

    # -------------------------
    # Service operations (fuel/repair)
    # -------------------------
    def refuel_ship(self, ship, amount=20):
        """
        Заправка як окрема логіка: витрачаємо паливо з інвентарю, беремо оплату.
        Працює навіть якщо FuelStation реалізований по-різному.
        """
        amount = max(1, int(amount))

        # Перевірка ресурсу
        if not self.inventory.has("fuel", amount):
            print("\033[91mНемає палива в інвентарі для заправки.\033[0m")
            return False

        # Спроба використати FuelStation якщо там є метод
        ok = False
        try:
            if hasattr(self.fuel_station, "refuel"):
                ok = self.fuel_station.refuel(ship, amount)
            elif hasattr(self.fuel_station, "serve"):
                ok = self.fuel_station.serve(ship, amount)
        except Exception:
            ok = False

        # Якщо FuelStation нічого не зробив — робимо мінімально самі:
        if not ok:
            # списати паливо
            ok = self.inventory.consume("fuel", amount)
            # трохи додати енергії кораблю (логіка сервісу)
            if ok and hasattr(ship, "energy"):
                ship.energy = min(100, ship.energy + int(amount / 2))

        if ok:
            self._charge(max(5, amount // 2), reason=f"заправка {ship.name} (+{amount} fuel)")
            self._safe_log(ship, note=f"Refuel: +{amount}")
            print(f"\033[92m{ship.name} заправлено. Energy={getattr(ship, 'energy', '?')}\033[0m")
            return True

        print("\033[91mЗаправка не вдалася.\033[0m")
        return False

    def repair_ship(self, ship, severity=15):
        """
        Ремонт: витрачаємо parts, піднімаємо health, беремо оплату.
        """
        severity = max(5, int(severity))
        parts_need = max(1, severity // 2)

        if not self.inventory.has("parts", parts_need):
            print("\033[91mНемає деталей (parts) для ремонту.\033[0m")
            return False

        ok = False
        try:
            if hasattr(self.repair_station, "repair"):
                ok = self.repair_station.repair(ship, severity)
            elif hasattr(self.repair_station, "serve"):
                ok = self.repair_station.serve(ship, severity)
        except Exception:
            ok = False

        if not ok:
            ok = self.inventory.consume("parts", parts_need)
            if ok and hasattr(ship, "health"):
                ship.health = min(100, ship.health + severity)

        if ok:
            self._charge(max(10, parts_need), reason=f"ремонт {ship.name} (+{severity} health)")
            # якщо ship має статуси — якщо health норм, повертаємо DOCKED/IDLE
            if hasattr(ship, "status") and hasattr(ship, "STATUS_DAMAGED") and hasattr(ship, "STATUS_DOCKED"):
                if ship.health >= 40 and ship.status == ship.STATUS_DAMAGED:
                    ship.status = ship.STATUS_DOCKED
            self._safe_log(ship, note=f"Repair: +{severity} health")
            print(f"\033[92m{ship.name} відремонтовано. Health={getattr(ship, 'health', '?')}\033[0m")
            return True

        print("\033[91mРемонт не вдався.\033[0m")
        return False

    # -------------------------
    # Mission flow (choice + event + result)
    # -------------------------
    def prepare_mission_for_ship(self, ship):
        """Генерує місію, показує вибір і застосовує випадкове рішення (або можна потім прив'язати до меню)."""
        if not getattr(ship, "mission", None):
            ship.mission = Mission.random_mission()

        m = ship.mission
        print(f"\n\033[96mМісія для {ship.name}: {m.brief() if hasattr(m, 'brief') else m.description}\033[0m")

        # Якщо місія має choices — вибираємо (рандомом, щоб була "нелінійність")
        if hasattr(m, "choices") and m.choices:
            print("\033[95mДоступні рішення:\033[0m")
            if hasattr(m, "show_choices"):
                m.show_choices()
            else:
                for i, c in enumerate(m.choices):
                    print(f"{i}. {c.get('title', '...')}")

            choice_index = random.randint(0, len(m.choices) - 1)
            print(f"\033[93mАвтовибір рішення: {choice_index}\033[0m")

            if hasattr(m, "apply_choice"):
                msg = m.apply_choice(choice_index)
                print(f"\033[92m{msg}\033[0m")

        return m

    def handle_event_for_ship(self, ship):
        """
        Викликає Event.random_event(ship) якщо він є.
        Якщо повертає True — подія була.
        """
        try:
            happened = Event.random_event(ship)
            if happened:
                # невеликий штраф/ефект, щоб подія була "не просто текст"
                # (але обережно, щоб не ламати)
                if hasattr(ship, "energy"):
                    ship.energy = max(0, ship.energy - random.randint(0, 6))
                self._safe_log(ship, note="Random event happened")
                print(f"\033[93mПодія вплинула на {ship.name}!\033[0m")
                return True
        except Exception:
            pass
        return False

    def complete_mission_rewards(self, ship, mission):
        """Нагороди з Mission (items + reward credits), якщо вони є."""
        reward_items = getattr(mission, "reward_items", None)
        reward = getattr(mission, "reward", None)

        if reward_items and isinstance(reward_items, dict):
            for item, qty in reward_items.items():
                try:
                    self.inventory.add(item, qty, reason=f"reward from {ship.name}")
                except Exception:
                    # якщо add без reason
                    self.inventory.add(item, qty)
            print("\033[92mНагорода (items) додана в інвентар.\033[0m")

        if reward is not None:
            self._earn(int(reward), reason=f"нагорода за місію ({ship.name})")

    # -------------------------
    # Orders logic
    # -------------------------
    def create_order_for_ship(self, ship, result_ok=True):
        """Створюємо замовлення і намагаємось виставити статус (якщо в Order є поля/методи)."""
        o = Order(ship)
        # пробуємо проставити статус
        if hasattr(o, "status"):
            o.status = "DONE" if result_ok else "FAILED"
        if hasattr(o, "set_status"):
            try:
                o.set_status("DONE" if result_ok else "FAILED")
            except Exception:
                pass
        self.orders.append(o)
        return o

    # -------------------------
    # Main scenario
    # -------------------------
    def execute_missions(self):
        """
        Основний сценарій:
        - для кожного корабля: підготовка місії (вибір), подія, виконання
        - якщо корабель пошкоджений -> шанс відправити в ремонт
        - створити order + лог
        """
        if not self.ships:
            print("Немає кораблів для виконання місій.")
            return

        print(f"\n\033[94m=== День {self.day}: запуск місій ===\033[0m")

        for ship in self.ships:
            # 1) Підготовка місії + вибір
            mission = self.prepare_mission_for_ship(ship)

            # 2) Випадкова подія ДО місії (щоб впливала на результат)
            self.handle_event_for_ship(ship)

            # 3) Виконати місію
            print(f"\033[97mВиконання місії для {ship.name}\033[0m")
            before_health = getattr(ship, "health", None)

            result = ship.perform_mission(self.inventory)

            # 4) Нагорода (якщо місія виконалась)
            if result:
                self.complete_mission_rewards(ship, mission)

            # 5) Авто-ремонт якщо дуже погано (логіка “процесу”)
            after_health = getattr(ship, "health", None)
            if after_health is not None and after_health < 40 and getattr(ship, "status", "") != getattr(ship, "STATUS_DESTROYED", "DESTROYED"):
                # 50% шанс що порт відправить в ремонт одразу
                if random.random() < 0.5:
                    print(f"\033[93m{ship.name} потребує ремонту. Порт запускає ремонт...\033[0m")
                    self.repair_ship(ship, severity=20)

            # 6) Замовлення + лог
            self.create_order_for_ship(ship, result_ok=bool(result))
            self._safe_log(ship, note=f"Mission result: {result}")

            # 7) Мікро-штраф якщо місія провалена
            if not result:
                self._charge(15, reason=f"штраф/витрати через провал місії ({ship.name})")

        self.day += 1
        print("\n\033[94mВсі місії за день виконано!\033[0m")

    def show_orders(self):
        if not self.orders:
            print("Немає жодного замовлення.")
            return
        print("\n=== Замовлення ===")
        for i, order in enumerate(self.orders, start=1):
            print(f"\n--- Order #{i} ---")
            try:
                order.show()
            except Exception:
                # fallback якщо order.show() нема
                print(order)

    # Додатково: простий метод для демо меню
    def demo_add_default_ships(self):
        """Щоб було зручно для захисту: швидко додати кілька кораблів."""
        if self.ships:
            return
        self.add_ship(Ship("Aurora", "shuttle", 6))
        self.add_ship(Ship("Titan", "cargo", 8))
        self.add_ship(Ship("Nova", "explorer", 5))
