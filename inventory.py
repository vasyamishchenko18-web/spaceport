import json
import os


class Inventory:
    DEFAULTS = {"fuel": 500, "parts": 200, "food": 300}

    def __init__(self, filename="data/inventory.json"):
        self.filename = filename
        self.data = dict(Inventory.DEFAULTS)
        self.load()
        self.ensure_defaults()

    # -------------------------
    # File IO
    # -------------------------
    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        self.data = loaded
            except Exception:
                # якщо файл битий — не валимо програму, беремо дефолти
                self.data = dict(Inventory.DEFAULTS)

    def save(self):
        # створити папку data/ якщо її нема
        folder = os.path.dirname(self.filename)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def ensure_defaults(self):
        """Додає відсутні ключі з DEFAULTS (щоб JSON міг бути неповний)."""
        changed = False
        for k, v in Inventory.DEFAULTS.items():
            if k not in self.data:
                self.data[k] = v
                changed = True
        if changed:
            self.save()

    # -------------------------
    # Validation helpers
    # -------------------------
    def _validate_qty(self, qty):
        try:
            qty = int(qty)
        except Exception:
            return None
        if qty <= 0:
            return None
        return qty

    # -------------------------
    # Core logic
    # -------------------------
    def has(self, name, qty):
        qty = self._validate_qty(qty)
        if qty is None:
            return False
        return int(self.data.get(name, 0)) >= qty

    def take(self, name, qty, reason=""):
        """
        Списати ресурс. Повертає True/False.
        reason — для демонстрації логіки (на захисті прикольно виглядає).
        """
        qty = self._validate_qty(qty)
        if qty is None:
            print(f"\033[91m[Inventory] Некоректна кількість: {qty}\033[0m")
            return False

        current = int(self.data.get(name, 0))
        if current < qty:
            print(f"\033[91m[Inventory] Не вистачає {name}: {current} < {qty}\033[0m")
            return False

        self.data[name] = current - qty
        self.save()
        if reason:
            print(f"\033[90m[Inventory] -{qty} {name} ({reason})\033[0m")
        return True

    def add(self, name, qty, reason=""):
        qty = self._validate_qty(qty)
        if qty is None:
            print(f"\033[91m[Inventory] Некоректна кількість для додавання\033[0m")
            return False

        self.data[name] = int(self.data.get(name, 0)) + qty
        self.save()
        if reason:
            print(f"\033[90m[Inventory] +{qty} {name} ({reason})\033[0m")
        return True

    # Сумісність зі старим кодом:
    def consume(self, name, qty):
        return self.take(name, qty, reason="mission/usage")

    # -------------------------
    # Display / diagnostics
    # -------------------------
    def show(self):
        for k, v in self.data.items():
            print(f"{k}: {v}")

    def summary(self):
        """Короткий рядок для меню/статусу."""
        return ", ".join([f"{k}={v}" for k, v in self.data.items()])

    def audit(self, low_level=50):
        """
        Показати, що закінчується (низький рівень ресурсів).
        """
        low = []
        for k, v in self.data.items():
            try:
                if int(v) <= int(low_level):
                    low.append((k, v))
            except Exception:
                pass

        if not low:
            print("\033[92m[Inventory] Все ок, ресурсів достатньо.\033[0m")
            return

        print("\033[93m[Inventory] УВАГА: низькі ресурси:\033[0m")
        for k, v in low:
            print(f"  - {k}: {v}")
