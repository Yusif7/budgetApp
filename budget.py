import json
from datetime import datetime

class Transaction:
    """
    Создаёт новую транзакцию.
    :param amount: сумма операции (float)
    :param category: категория (str)
    :param t_type: тип ('income' или 'expense')
    :param date: дата в формате 'YYYY-MM-DD' (по умолчанию — сегодня)
    """
    def __init__(self, amount, category, t_type, date=None):
        self.amount = amount
        self.category = category
        self.t_type = t_type
        self.date = date if date else datetime.now().strftime("%Y-%m-%d")

    def __str__(self):
        # Возвращает читаемое представление транзакции
        sign = '+' if self.t_type == "income" else '-'
        return f"{sign}{self.amount} ({self.category}) — {self.date}"


class Budget:
    def __init__(self, filename="budget_data.json"):
        # Создаёт бюджет и пытается загрузить данные из файла
        self.transactions = [] # список всех транзакций
        self.filename = filename
        self.load_data()

    def add_transaction(self, transaction):
        """
        Добавляет транзакцию в бюджет.
        :param transaction: объект Transaction
        """
        self.transactions.append(transaction)
        self.save_data()  # Сохраняем при каждом изменении

    def get_balance(self):
        # Возвращает текущий баланс
        income = sum(t.amount for t in self.transactions if t.t_type == 'income')
        expense = sum(t.amount for t in self.transactions if t.t_type == 'expense')
        return income - expense

    def get_summary(self):
        # Показывает все транзакции
        for t in self.transactions:
            print(t)

    def get_statistics_by_category(self):
        # Показывает расходы и доходы по категориям
        stats = {}
        for t in self.transactions:
            stats[t.category] = stats.get(t.category, 0) + (t.amount if t.t_type == 'income' else -t.amount)
        return stats

    def save_data(self):
        # Сохраняет транзакции в JSON файл
        # Проходит по всем транзакциям и добавляет их в виде словарей в список
        data = [
            {"amount": t.amount, "category": t.category, "t_type": t.t_type, "date": t.date}
            for t in self.transactions
        ]
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load_data(self):
        # Загружает транзакции из JSON файла (если файл существует)
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                """
                    Проходит по каждому словарю item в data.
                    Создаёт объект Transaction из этого словаря.
                    Добавляет его в новый список.
                    превращает,то что ранее было добавлено с помощью сейв в список дата:
                    [
                        {"amount": 200, "category": "Еда", "t_type": "расход"},
                        {"amount": 1000, "category": "Зарплата", "t_type": "доход"}
                    ]
                    в это:
                    [
                        Transaction(amount=200, category="Еда", t_type="расход"),
                        Transaction(amount=1000, category="Зарплата", t_type="доход")
                    ]
                """
                self.transactions = [Transaction(**item) for item in data]
        except FileNotFoundError:
            self.transactions = []

    def edit_transaction(self, index, new_amount=None, new_category=None):
        """
        Редактирует выбранную транзакцию по индексу.
        """
        try:
            transaction = self.transactions[index]
            if new_amount is not None:
                transaction.amount = new_amount
            if new_category is not None:
                transaction.category = new_category
            self.save_data()
            print("✅ Транзакция успешно изменена.")
        except IndexError:
            print("Ошибка: транзакция с таким номером не найдена.")

    def delete_transaction(self, index):
        """
        Удаляет транзакцию по индексу.
        """
        try:
            removed = self.transactions.pop(index)
            self.save_data()
            print(f"✅ Удалена транзакция: {removed}")
        except IndexError:
            print("Ошибка: неверный номер транзакции.")

    def get_transactions_by_date(self, start_date, end_date):
        """
        Фильтрует транзакции по диапазону дат.
        :param start_date: начальная дата (строка 'YYYY-MM-DD')
        :param end_date: конечная дата (строка 'YYYY-MM-DD')
        """
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")

            filtered = [
                t for t in self.transactions
                if start <= datetime.strptime(t.date, "%Y-%m-%d") <= end
            ]

            if not filtered:
                print("Нет транзакций в указанном диапазоне.")
            else:
                for t in filtered:
                    print(t)

        except ValueError:
            print("Ошибка: неверный формат даты. Используйте YYYY-MM-DD.")

class BudgetApp:
    def __init__(self):
        # Создаём экземпляр приложения и пустой бюджет
        self.budget = Budget()

    def run(self):
        # Запускает главное меню
        while True:
            print("\n=== Budget Manager ===")
            print("1. Добавить доход")
            print("2. Добавить расход")
            print("3. Показать все транзакции")
            print("4. Показать баланс")
            print("5. Показать статистику по категориям")
            print("6. Редактировать транзакцию")
            print("7. Удалить транзакцию")
            print("8. Показать транзакции за период")  # 🆕 новый пункт
            print("9. Выход")

            choice = input("Выберите пункт меню (1-9): ")

            if choice == "1":
                self.add_income()
            elif choice == "2":
                self.add_expense()
            elif choice == "3":
                self.show_transactions()
            elif choice == "4":
                print(f"Текущий баланс: {self.budget.get_balance()}")
            elif choice == "5":
                print(self.budget.get_statistics_by_category())
            elif choice == "6":
                self.edit_transaction()
            elif choice == "7":
                self.delete_transaction()
            elif choice == "8":
                self.filter_by_date()  # 🆕
            elif choice == "9":
                print("Выход из программы. До встречи!")
                break
            else:
                print("Неверный выбор, попробуйте снова.")

    def add_income(self):
        """Добавление дохода"""
        try:
            amount = float(input("Введите сумму дохода: "))
            category = input("Введите категорию (например, Зарплата): ")
            transaction = Transaction(amount, category, "income")
            self.budget.add_transaction(transaction)
            print("✅ Доход успешно добавлен.")
        except ValueError:
            print("Ошибка: введите число для суммы.")

    def add_expense(self):
        """Добавление расхода"""
        try:
            amount = float(input("Введите сумму расхода: "))
            category = input("Введите категорию (например, Еда): ")
            transaction = Transaction(amount, category, "expense")
            self.budget.add_transaction(transaction)
            print("✅ Расход успешно добавлен.")
        except ValueError:
            print("Ошибка: введите число для суммы.")

    def show_transactions(self):
        """Показывает список с индексами"""
        print("\n=== Список транзакций ===")
        for i, t in enumerate(self.budget.transactions):
            print(f"{i}. {t}")

    def edit_transaction(self):
        """Позволяет редактировать выбранную транзакцию"""
        self.show_transactions()
        try:
            index = int(input("Введите номер транзакции для редактирования: "))
            new_amount = input("Введите новую сумму (или Enter, чтобы оставить ту же): ")
            new_category = input("Введите новую категорию (или Enter, чтобы оставить ту же): ")

            new_amount = float(new_amount) if new_amount else None
            new_category = new_category if new_category else None

            self.budget.edit_transaction(index, new_amount, new_category)
        except ValueError:
            print("Ошибка: введите корректное число для суммы или индекса.")

    def delete_transaction(self):
        """Удаляет выбранную транзакцию"""
        self.show_transactions()
        try:
            index = int(input("Введите номер транзакции для удаления: "))
            self.budget.delete_transaction(index)
        except ValueError:
            print("Ошибка: индекс должен быть числом.")

    def filter_by_date(self):
        """Запрашивает у пользователя даты и показывает транзакции в диапазоне"""
        start_date = input("Введите начальную дату (YYYY-MM-DD): ")
        end_date = input("Введите конечную дату (YYYY-MM-DD): ")
        self.budget.get_transactions_by_date(start_date, end_date)

if __name__ == "__main__":
    app = BudgetApp()
    app.run()
