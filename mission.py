import random


class Mission:
    """
    Mission тепер має:
    - тип / дистанцію / ризик
    - нагороду
    - вибір перед стартом (choices + наслідки)
    """

    TYPES = ["CARGO", "PASSENGERS", "EXPEDITION", "REPAIR"]
    TYPE_TO_TEXT = {
        "CARGO": "доставка вантажу",
        "PASSENGERS": "перевезення пасажирів",
        "EXPEDITION": "експедиція в космос",
        "REPAIR": "ремонт станції",
    }

    def __init__(
        self,
        description,
        resources_needed,
        energy_cost,
        mission_type="EXPEDITION",
        distance=100,
        risk=2,
        reward_items=None,
        reward=0,
        choices=None
    ):
        # Сумісні поля (як було)
        self.description = description
        self.resources_needed = resources_needed
        self.energy_cost = energy_cost

        # Нова логіка
        self.mission_type = mission_type
        self.distance = distance          # умовна дистанція
        self.risk = risk                  # 1..5
        self.reward_items = reward_items or {}
        self.reward = reward              # умовні кредити
        self.choices = choices or self._default_choices()

    # -------------------------
    # Choices logic
    # -------------------------
    def _default_choices(self):
        """
        Кожен варіант змінює параметри місії.
        """
        return [
            {
                "title": "Летіти без відхилень (швидко)",
                "effects": {
                    "fuel_mult": 1.0,
                    "energy_mult": 1.0,
                    "risk_delta": +1,
                    "reward_delta": +10
                }
            },
            {
                "title": "Безпечний маршрут (довше)",
                "effects": {
                    "fuel_mult": 1.2,
                    "energy_mult": 1.1,
                    "risk_delta": -1,
                    "reward_delta": 0
                }
            },
            {
                "title": "Економія ресурсів (ризиковано)",
                "effects": {
                    "fuel_mult": 0.85,
                    "energy_mult": 0.9,
                    "risk_delta": +2,
                    "reward_delta": +20
                }
            },
        ]

    def apply_choice(self, choice_index):
        """
        Застосувати вибір користувача.
        """
        if not self.choices:
            return "Немає доступних рішень."

        if choice_index < 0 or choice_index >= len(self.choices):
            return "Неправильний вибір."

        choice = self.choices[choice_index]
        eff = choice["effects"]

        # Змінюємо ресурси
        for res in self.resources_needed:
            self.resources_needed[res] = int(
                self.resources_needed[res] * eff.get("fuel_mult", 1.0)
            )

        # Змінюємо енергію
        self.energy_cost = int(self.energy_cost * eff.get("energy_mult", 1.0))

        # Змінюємо ризик
        self.risk = max(1, min(5, self.risk + eff.get("risk_delta", 0)))

        # Змінюємо нагороду
        self.reward += eff.get("reward_delta", 0)

        return f"Обрано: {choice['title']}"

    # -------------------------
    # Display helpers
    # -------------------------
    def brief(self):
        return (
            f"{self.description} | "
            f"дистанція={self.distance} | "
            f"ризик={self.risk} | "
            f"енергія={self.energy_cost}"
        )

    def show_choices(self):
        for i, c in enumerate(self.choices):
            print(f"{i}. {c['title']}")

    # -------------------------
    # Factory
    # -------------------------
    @staticmethod
    def random_mission():
        m_type = random.choice(Mission.TYPES)
        desc = Mission.TYPE_TO_TEXT[m_type]

        distance = random.randint(50, 300)
        risk = random.randint(1, 5)

        resources = {
            "fuel": random.randint(10, 50),
            "parts": random.randint(0, 20)
        }

        energy = random.randint(5, 20)

        reward_items = {}
        if random.random() < 0.6:
            reward_items["food"] = random.randint(5, 30)

        reward = random.randint(20, 100)

        return Mission(
            description=desc,
            resources_needed=resources,
            energy_cost=energy,
            mission_type=m_type,
            distance=distance,
            risk=risk,
            reward_items=reward_items,
            reward=reward
        )
