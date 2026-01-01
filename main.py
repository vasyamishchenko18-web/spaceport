from spaceport import SpacePort
from randomgen import RandomGenerator
from mission import Mission


def print_help():
    print("\nДоступні команди:")
    print("  help              - показати команди")
    print("  status            - стан порту (доки/ресурси/баланс)")
    print("  ships             - список кораблів")
    print("  arrivals          - згенерувати прибуття кораблів (рандом)")
    print("  demo              - додати 3 кораблі для демонстрації")
    print("  plan              - створити місію для корабля + вибір рішення")
    print("  service           - сервіс корабля (заправка/ремонт)")
    print("  missions          - виконати місії (день)")
    print("  orders            - показати замовлення")
    print("  exit              - вихід")


def main():
    port = SpacePort()
    rand_gen = RandomGenerator(port)

    print("=== Ласкаво просимо до космічного порту ===")
    print_help()

    while True:
        cmd = input("\nКоманда: ").strip().lower()

        if cmd in ("help", "?"):
            print_help()

        elif cmd == "status":
            port.show_status()

        elif cmd == "ships":
            if not port.ships:
                print("Кораблів немає. Зроби arrivals або demo.")
                continue
            print("\n=== Кораблі ===")
            for s in port.ships:
                status = getattr(s, "status", "N/A")
                print(f"- {s.name} | type={s.type} | crew={s.crew_count} | energy={s.energy} | health={s.health} | status={status}")

        elif cmd == "arrivals":
            try:
                count = int(input("Скільки кораблів прибуває одночасно? "))
                rand_gen.generate_ships(count)
                print("Кораблі додані.")
            except ValueError:
                print("Введіть число!")

        elif cmd == "demo":
            # додасть дефолтні кораблі (у spaceport.py ми зробили цей метод)
            if hasattr(port, "demo_add_default_ships"):
                port.demo_add_default_ships()
                print("Demo-кораблі додані.")
            else:
                print("Нема demo-методу в SpacePort.")

        elif cmd == "plan":
            if not port.ships:
                print("Спочатку додай кораблі (arrivals або demo).")
                continue

            name = input("Назва корабля: ").strip()
            ship = port.find_ship(name) if hasattr(port, "find_ship") else None
            if not ship:
                print("Корабель не знайдено.")
                continue

            # Створюємо місію і даємо вибір користувачу
            mission = Mission.random_mission()
            ship.mission = mission

            print(f"\nМісія призначена: {mission.brief() if hasattr(mission, 'brief') else mission.description}")

            if hasattr(mission, "choices") and mission.choices:
                print("\nОбери рішення (0/1/2...):")
                if hasattr(mission, "show_choices"):
                    mission.show_choices()
                else:
                    for i, c in enumerate(mission.choices):
                        print(f"{i}. {c.get('title', '...')}")

                try:
                    idx = int(input("Твій вибір: "))
                    if hasattr(mission, "apply_choice"):
                        msg = mission.apply_choice(idx)
                        print(msg)
                except ValueError:
                    print("Ок, рішення не обрано (залишилось за замовчуванням).")

        elif cmd == "service":
            if not port.ships:
                print("Нема кораблів.")
                continue

            name = input("Назва корабля: ").strip()
            ship = port.find_ship(name) if hasattr(port, "find_ship") else None
            if not ship:
                print("Корабель не знайдено.")
                continue

            print("\nСервіс: 1) заправка  2) ремонт")
            choice = input("Вибір (1/2): ").strip()

            if choice == "1":
                try:
                    amt = int(input("Скільки fuel використати з інвентаря? "))
                except ValueError:
                    amt = 20
                port.refuel_ship(ship, amt)

            elif choice == "2":
                try:
                    sev = int(input("Сила ремонту (наприклад 15/20/30): "))
                except ValueError:
                    sev = 20
                port.repair_ship(ship, sev)
            else:
                print("Невірний вибір.")

        elif cmd == "missions":
            port.execute_missions()

        elif cmd == "orders":
            port.show_orders()

        elif cmd == "exit":
            print("Симуляція завершена. До зустрічі!")
            break

        else:
            print("Невідома команда! Напиши help.")


if __name__ == "__main__":
    main()
