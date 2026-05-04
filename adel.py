import tkinter as tk
from tkinter import messagebox, ttk
import requests
import json
import os
from datetime import datetime

# Настройки API
API_URL = "https://v6.exchangerate-api.com/v6/YOUR_API_KEY/latest/"
# Замените YOUR_API_KEY на ваш реальный ключ, полученный на exchangerate-api.com

class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter (Конвертер валют)")
        self.root.geometry("400x500")
        
        self.history_file = "history.json"
        self.currencies = ["RUB", "USD", "EUR", "CNY", "GBP"] # Базовый список, можно расширить
        
        self.create_widgets()
        self.load_history()

    def create_widgets(self):
        # Выбор валюты "Из"
        tk.Label(self.root, text="Из валюты:", font=("Arial", 10)).pack(pady=5)
        self.from_currency = ttk.Combobox(self.root, values=self.currencies, state="readonly")
        self.from_currency.set("RUB")
        self.from_currency.pack(pady=5)

        # Выбор валюты "В"
        tk.Label(self.root, text="В валюту:", font=("Arial", 10)).pack(pady=5)
        self.to_currency = ttk.Combobox(self.root, values=self.currencies, state="readonly")
        self.to_currency.set("USD")
        self.to_currency.pack(pady=5)

        # Ввод суммы
        tk.Label(self.root, text="Сумма:", font=("Arial", 10)).pack(pady=5)
        self.amount_entry = tk.Entry(self.root)
        self.amount_entry.pack(pady=5)

        # Кнопка конвертации
        convert_btn = tk.Button(self.root, text="Конвертировать", command=self.convert_currency, bg="#4CAF50", fg="white")
        convert_btn.pack(pady=10)

        # Результат
        self.result_label = tk.Label(self.root, text="", font=("Arial", 12, "bold"))
        self.result_label.pack(pady=10)

        # Таблица истории
        tk.Label(self.root, text="История конвертаций:", font=("Arial", 10)).pack(pady=5)
        columns = ("date", "from", "to", "amount", "result")
        self.history_tree = ttk.Treeview(self.root, columns=columns, show="headings", height=8)
        
        self.history_tree.heading("date", text="Дата")
        self.history_tree.heading("from", text="Из")
        self.history_tree.heading("to", text="В")
        self.history_tree.heading("amount", text="Сумма")
        self.history_tree.heading("result", text="Результат")
        
        self.history_tree.column("date", width=100)
        self.history_tree.column("from", width=50)
        self.history_tree.column("to", width=50)
        self.history_tree.column("amount", width=70)
        self.history_tree.column("result", width=100)
        
        self.history_tree.pack(pady=5)

    def validate_input(self):
        amount_str = self.amount_entry.get()
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError("Сумма должна быть положительной.")
            return amount
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное положительное число.")
            return None

    def convert_currency(self):
        amount = self.validate_input()
        if amount is None:
            return

        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()

        try:
            # Запрос к API
            response = requests.get(f"{API_URL}{from_curr}")
            response.raise_for_status()
            data = response.json()

            if "conversion_rates" not in data:
                raise Exception("Ошибка в данных API")

            rate = data["conversion_rates"].get(to_curr)
            if not rate:
                messagebox.showerror("Ошибка", f"Курс для валюты {to_curr} не найден.")
                return

            result = amount * rate
            result_text = f"{amount} {from_curr} = {result:.2f} {to_curr}"
            
            self.result_label.config(text=result_text)
            
            # Сохранение в историю
            self.add_to_history(from_curr, to_curr, amount, result)

        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка сети", f"Не удалось получить данные: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def add_to_history(self, from_c, to_c, amount, result):
        history_entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "from": from_c,
            "to": to_c,
            "amount": amount,
            "result": round(result, 2)
        }
        
        history = self.load_history()
        history.append(history_entry)
        
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4, ensure_ascii=False)
        
        self.update_history_table()

    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return []
        return []

    def update_history_table(self):
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)
        
        history = self.load_history()
        for entry in reversed(history): # Показываем новые сверху
            self.history_tree.insert("", "end", values=(
                entry["date"], entry["from"], entry["to"], entry["amount"], entry["result"]
            ))

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverterApp(root)
    root.mainloop()
