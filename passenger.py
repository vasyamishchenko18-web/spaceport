import random


class Passenger:
    def __init__(self, name):
        self.name = name
        self.ticket = None

        # "людський фактор"
        self.mood = random.randint(40, 100)     # 0..100
        self.health = random.randint(70, 100)   # 0..100
        self.vip = random.random() < 0.1        # 10% VIP

    def assign_ticket(self, ticket):
        self.ticket = ticket

    def can_board(self, ship):
        """
        Перевірка, чи пасажир може летіти.
        """
        if self.health < 30:
            return False
        if self.mood < 20:
            return False
        return True

    def react_to_event(self, severity=1):
        """
        Реакція на події (викликається неявно через логіку корабля/місії).
        """
        mood_loss = random.randint(2, 6) * severity
        self.mood = max(0, self.mood - mood_loss)

        # шанс проблем зі здоров'ям
        if random.random() < 0.05 * severity:
            self.health = max(0, self.health - random.randint(5, 15))

    def complain(self):
        """
        Пасажир може поскаржитись → проблема для порту.
        """
        if self.vip:
            return "VIP complaint"
        return "complaint"

    def satisfaction(self):
        """
        Узагальнена оцінка задоволеності.
        """
        return int((self.mood + self.health) / 2)

    def __str__(self):
        tag = "VIP" if self.vip else "STD"
        return f"{self.name} ({tag}, mood={self.mood}, health={self.health})"
