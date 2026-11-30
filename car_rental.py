import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CARS_FILE = os.path.join(APP_DIR, "cars.csv")
ORDERS_FILE = os.path.join(APP_DIR, "orders.csv")

CAR_FIELDS = ["brand", "model", "plate", "year", "color", "price", "car_class", "transmission", "status"]
ORDER_FIELDS = ["id", "client", "iin", "phone", "license", "age", "experience",
                "brand", "model", "plate", "start", "end", "days", "base",
                "services", "discount", "total", "status", "actual_return", "fine"]


def default_cars():
    rows = [
        ("Toyota", "Camry", "001AAA01", 2022, "Белый", 18000, "Комфорт", "Автомат"),
        ("Hyundai", "Elantra", "002BBB01", 2021, "Серый", 13000, "Эконом", "Автомат"),
        ("Kia", "K5", "003CCC01", 2023, "Чёрный", 19000, "Комфорт", "Автомат"),
        ("BMW", "520i", "004DDD01", 2020, "Чёрный", 35000, "Бизнес", "Автомат"),
        ("Mercedes-Benz", "E200", "005EEE01", 2021, "Синий", 40000, "Бизнес", "Автомат"),
        ("Toyota", "Land Cruiser", "006FFF01", 2022, "Белый", 60000, "Внедорожник", "Автомат"),
        ("Hyundai", "Tucson", "007GGG01", 2023, "Зелёный", 25000, "Внедорожник", "Автомат"),
        ("Chevrolet", "Cobalt", "008HHH01", 2021, "Серебристый", 10000, "Эконом", "Механика"),
        ("Volkswagen", "Polo", "009III01", 2020, "Красный", 11000, "Эконом", "Механика"),
        ("Lexus", "ES 250", "010JJJ01", 2022, "Белый", 42000, "Бизнес", "Автомат"),
    ]
    return [dict(zip(CAR_FIELDS, map(str, row)), status="Свободен") for row in rows]


class RentalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Прокат автомобилей")
        self.root.geometry("1250x820")
        self.root.minsize(1000, 650)
        self.cars = self.load_csv(CARS_FILE, CAR_FIELDS, default_cars())
        self.orders = self.load_csv(ORDERS_FILE, ORDER_FIELDS, [])
        self.next_id = max([int(o.get("id", 0) or 0) for o in self.orders] + [0]) + 1
        self.selected_order_id = None
        self.brand_models = {}
        for car in self.cars:
            self.brand_models.setdefault(car["brand"], [])
            if car["model"] not in self.brand_models[car["brand"]]:
                self.brand_models[car["brand"]].append(car["model"])
        self.build_ui()
        self.refresh_all()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def load_csv(self, path, fields, default):
        if not os.path.exists(path):
            return [dict(x) for x in default]
        try:
            with open(path, "r", newline="", encoding="utf-8-sig") as f:
                return list(csv.DictReader(f))
        except (OSError, csv.Error) as exc:
            messagebox.showwarning("Файл", f"Не удалось прочитать {os.path.basename(path)}:\n{exc}")
            return [dict(x) for x in default]

    def save_csv(self, path, fields, rows):
        try:
            temp = path + ".tmp"
            with open(temp, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
                writer.writeheader()
                writer.writerows(rows)
            os.replace(temp, path)
        except (OSError, csv.Error) as exc:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить {os.path.basename(path)}:\n{exc}")

    def save_all(self):
        self.save_csv(CARS_FILE, CAR_FIELDS, self.cars)
        self.save_csv(ORDERS_FILE, ORDER_FIELDS, self.orders)

    def build_ui(self):
        outer = ttk.Frame(self.root, padding=8)
        outer.pack(fill="both", expand=True)
        self.notebook = ttk.Notebook(outer)
        self.notebook.pack(fill="both", expand=True)

        self.rent_tab = ttk.Frame(self.notebook, padding=8)
        self.orders_tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(self.rent_tab, text="Оформление аренды")
        self.notebook.add(self.orders_tab, text="Заказы и управление")

        self.build_rent_tab()
        self.build_orders_tab()

    def build_rent_tab(self):
        tab = self.rent_tab
        tab.columnconfigure(0, weight=1)
        tab.columnconfigure(1, weight=1)
        client = ttk.LabelFrame(tab, text="Данные клиента", padding=10)
        client.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        carbox = ttk.LabelFrame(tab, text="Выбор автомобиля", padding=10)
        carbox.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        dates = ttk.LabelFrame(tab, text="Срок аренды", padding=10)
        dates.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        services = ttk.LabelFrame(tab, text="Дополнительные услуги", padding=10)
        services.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        calc = ttk.LabelFrame(tab, text="Расчёт стоимости", padding=10)
        calc.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=5)

        self.client_vars = {}
        fields = [("Ф. И. О.", "client"), ("ИИН (12 цифр)", "iin"), ("Телефон", "phone"),
                  ("Водительское удостоверение", "license"), ("Возраст", "age"), ("Стаж вождения (лет)", "experience")]
        for r, (label, key) in enumerate(fields):
            ttk.Label(client, text=label).grid(row=r, column=0, sticky="w", pady=3)
            var = tk.StringVar()
            self.client_vars[key] = var
            ttk.Entry(client, textvariable=var, width=30).grid(row=r, column=1, sticky="ew", pady=3)

        self.brand_var = tk.StringVar()
        self.model_var = tk.StringVar()
        self.class_var = tk.StringVar()
        self.trans_var = tk.StringVar()
        self.car_var = tk.StringVar()
        ttk.Label(carbox, text="Марка").grid(row=0, column=0, sticky="w", pady=3)
        self.brand_cb = ttk.Combobox(carbox, textvariable=self.brand_var, state="readonly")
        self.brand_cb.grid(row=0, column=1, sticky="ew", pady=3)
        self.brand_cb.bind("<<ComboboxSelected>>", self.update_models)
        ttk.Label(carbox, text="Модель").grid(row=1, column=0, sticky="w", pady=3)
        self.model_cb = ttk.Combobox(carbox, textvariable=self.model_var, state="readonly")
        self.model_cb.grid(row=1, column=1, sticky="ew", pady=3)
        self.model_cb.bind("<<ComboboxSelected>>", self.select_car)
        ttk.Label(carbox, text="Класс").grid(row=2, column=0, sticky="w", pady=3)
        self.class_cb = ttk.Combobox(carbox, textvariable=self.class_var, state="readonly",
                                     values=["Эконом", "Комфорт", "Бизнес", "Внедорожник"])
        self.class_cb.grid(row=2, column=1, sticky="ew", pady=3)
        ttk.Label(carbox, text="Коробка передач").grid(row=3, column=0, sticky="w", pady=3)
        self.trans_cb = ttk.Combobox(carbox, textvariable=self.trans_var, state="readonly",
                                     values=["Автомат", "Механика"])
        self.trans_cb.grid(row=3, column=1, sticky="ew", pady=3)
        ttk.Label(carbox, text="Свободный автомобиль").grid(row=4, column=0, sticky="w", pady=3)
        self.car_cb = ttk.Combobox(carbox, textvariable=self.car_var, state="readonly", width=30)
        self.car_cb.grid(row=4, column=1, sticky="ew", pady=3)
        self.car_cb.bind("<<ComboboxSelected>>", self.car_choice_changed)
        carbox.columnconfigure(1, weight=1)

        self.start_var = tk.StringVar(value=date.today().isoformat())
        self.end_var = tk.StringVar(value=date.today().isoformat())
        ttk.Label(dates, text="Дата начала (ГГГГ-ММ-ДД)").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(dates, textvariable=self.start_var, width=20).grid(row=0, column=1, sticky="w", pady=4)
        ttk.Label(dates, text="Дата возврата (ГГГГ-ММ-ДД)").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(dates, textvariable=self.end_var, width=20).grid(row=1, column=1, sticky="w", pady=4)
        ttk.Button(dates, text="Рассчитать", command=self.calculate).grid(row=2, column=0, columnspan=2, pady=6)

        self.service_prices = {"Детское кресло": 2000, "Навигатор": 1500,
                               "Дополнительный водитель": 3000, "Расширенная страховка": 5000,
                               "Доставка автомобиля по адресу": 4000}
        self.service_vars = {}
        for r, (name, price) in enumerate(self.service_prices.items()):
            var = tk.BooleanVar()
            self.service_vars[name] = var
            ttk.Checkbutton(services, text=f"{name} — {price:,} ₸/сутки".replace(",", " "),
                            variable=var, command=self.calculate).grid(row=r, column=0, sticky="w", pady=3)

        self.result_vars = {k: tk.StringVar(value="0 ₸") for k in ["days", "base", "extras", "discount", "total"]}
        labels = [("Дней", "days"), ("Основная стоимость", "base"), ("Услуги", "extras"),
                  ("Скидка", "discount"), ("Итого", "total")]
        for i, (label, key) in enumerate(labels):
            ttk.Label(calc, text=label + ":").grid(row=0, column=i * 2, sticky="e", padx=4)
            ttk.Label(calc, textvariable=self.result_vars[key], font=("Arial", 10, "bold")).grid(
                row=0, column=i * 2 + 1, sticky="w", padx=4)
        ttk.Button(calc, text="Оформить аренду", command=self.create_order).grid(
            row=1, column=0, columnspan=10, pady=10)

    def build_orders_tab(self):
        tab = self.orders_tab
        filters = ttk.LabelFrame(tab, text="Поиск и фильтрация", padding=8)
        filters.pack(fill="x", pady=(0, 8))
        self.search_var = tk.StringVar()
        self.filter_brand = tk.StringVar(value="Все")
        self.filter_class = tk.StringVar(value="Все")
        self.filter_status = tk.StringVar(value="Все")
        ttk.Label(filters, text="Ф. И. О. / госномер:").pack(side="left")
        search = ttk.Entry(filters, textvariable=self.search_var, width=22)
        search.pack(side="left", padx=5)
        search.bind("<KeyRelease>", lambda e: self.refresh_orders())
        ttk.Label(filters, text="Марка:").pack(side="left", padx=(8, 2))
        self.filter_brand_cb = ttk.Combobox(filters, textvariable=self.filter_brand, state="readonly", width=14)
        self.filter_brand_cb.pack(side="left")
        self.filter_brand_cb.bind("<<ComboboxSelected>>", lambda e: self.refresh_orders())
        ttk.Label(filters, text="Класс:").pack(side="left", padx=(8, 2))
        self.filter_class_cb = ttk.Combobox(filters, textvariable=self.filter_class, state="readonly",
                                            values=["Все", "Эконом", "Комфорт", "Бизнес", "Внедорожник"], width=14)
        self.filter_class_cb.pack(side="left")
        self.filter_class_cb.bind("<<ComboboxSelected>>", lambda e: self.refresh_orders())
        ttk.Label(filters, text="Статус:").pack(side="left", padx=(8, 2))
        self.filter_status_cb = ttk.Combobox(filters, textvariable=self.filter_status, state="readonly",
                                             values=["Все", "Активен", "Завершён", "Отменён"], width=12)
        self.filter_status_cb.pack(side="left")
        self.filter_status_cb.bind("<<ComboboxSelected>>", lambda e: self.refresh_orders())
        ttk.Button(filters, text="Показать все", command=self.reset_filters).pack(side="left", padx=8)

        columns = ("client", "car", "plate", "start", "end", "days", "total", "status")
        self.order_tree = ttk.Treeview(tab, columns=columns, show="headings", height=15)
        headers = ["Клиент", "Автомобиль", "Госномер", "Дата начала", "Дата возврата", "Дней", "Сумма", "Статус"]
        widths = [170, 150, 100, 100, 100, 55, 100, 90]
        for col, heading, width in zip(columns, headers, widths):
            self.order_tree.heading(col, text=heading)
            self.order_tree.column(col, width=width, minwidth=55, anchor="center")
        yscroll = ttk.Scrollbar(tab, orient="vertical", command=self.order_tree.yview)
        xscroll = ttk.Scrollbar(tab, orient="horizontal", command=self.order_tree.xview)
        self.order_tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.order_tree.pack(fill="both", expand=True, side="top")
        yscroll.pack(side="right", fill="y")
        xscroll.pack(fill="x")
        self.order_tree.bind("<<TreeviewSelect>>", self.order_selected)

        buttons = ttk.Frame(tab)
        buttons.pack(fill="x", pady=8)
        for text, command in [("Оформить возврат", self.return_car), ("Изменить заказ", self.edit_order),
                              ("Отменить аренду", self.cancel_order), ("Удалить запись", self.delete_order),
                              ("Подробности", self.order_details)]:
            ttk.Button(buttons, text=text, command=command).pack(side="left", padx=4)

        catalog = ttk.LabelFrame(tab, text="Каталог автомобилей", padding=6)
        catalog.pack(fill="both", expand=True, pady=5)
        carcols = ("brand", "model", "plate", "year", "color", "price", "class", "trans", "status")
        self.car_tree = ttk.Treeview(catalog, columns=carcols, show="headings", height=7)
        carheads = ["Марка", "Модель", "Госномер", "Год", "Цвет", "Цена/сутки", "Класс", "КПП", "Статус"]
        carwidths = [100, 110, 100, 55, 85, 100, 100, 80, 90]
        for c, h, w in zip(carcols, carheads, carwidths):
            self.car_tree.heading(c, text=h)
            self.car_tree.column(c, width=w, minwidth=50, anchor="center")
        cy = ttk.Scrollbar(catalog, orient="vertical", command=self.car_tree.yview)
        cx = ttk.Scrollbar(catalog, orient="horizontal", command=self.car_tree.xview)
        self.car_tree.configure(yscrollcommand=cy.set, xscrollcommand=cx.set)
        self.car_tree.pack(fill="both", expand=True, side="top")
        cy.pack(side="right", fill="y")
        cx.pack(fill="x")

    def update_models(self, event=None):
        brand = self.brand_var.get()
        self.model_cb["values"] = self.brand_models.get(brand, [])
        self.model_var.set("")
        self.select_car()

    def select_car(self, event=None):
        brand, model = self.brand_var.get(), self.model_var.get()
        candidates = [c for c in self.cars if c["brand"] == brand and c["model"] == model]
        if candidates:
            self.class_var.set(candidates[0]["car_class"])
            self.trans_var.set(candidates[0]["transmission"])
        self.update_car_choices()

    def update_car_choices(self):
        candidates = [c for c in self.cars if c["status"] == "Свободен"]
        if self.brand_var.get():
            candidates = [c for c in candidates if c["brand"] == self.brand_var.get()]
        if self.model_var.get():
            candidates = [c for c in candidates if c["model"] == self.model_var.get()]
        if self.class_var.get():
            candidates = [c for c in candidates if c["car_class"] == self.class_var.get()]
        if self.trans_var.get():
            candidates = [c for c in candidates if c["transmission"] == self.trans_var.get()]
        self.car_options = {f'{c["brand"]} {c["model"]} | {c["plate"]} | {c["price"]} ₸/сутки': c for c in candidates}
        self.car_cb["values"] = list(self.car_options)
        if self.car_var.get() not in self.car_options:
            self.car_var.set("")

    def car_choice_changed(self, event=None):
        self.calculate()

    def car_for_form(self):
        return self.car_options.get(self.car_var.get())

    def rental_period(self):
        start = datetime.strptime(self.start_var.get().strip(), "%Y-%m-%d").date()
        end = datetime.strptime(self.end_var.get().strip(), "%Y-%m-%d").date()
        if start < date.today():
            raise ValueError("Нельзя выбрать прошедшую дату начала.")
        if end <= start:
            raise ValueError("Дата возврата должна быть позже даты начала.")
        return start, end, (end - start).days

    def calculate_values(self):
        _, _, days = self.rental_period()
        car = self.car_for_form()
        if not car:
            raise ValueError("Выберите свободный автомобиль.")
        base = days * int(car["price"])
        extras = sum(price for name, price in self.service_prices.items() if self.service_vars[name].get()) * days
        rate = 0.15 if days >= 30 else 0.10 if days >= 14 else 0.05 if days >= 7 else 0
        discount = round((base + extras) * rate)
        return days, base, extras, discount, base + extras - discount, rate

    def calculate(self):
        try:
            days, base, extras, discount, total, _ = self.calculate_values()
            values = {"days": f"{days}", "base": f"{base:,} ₸", "extras": f"{extras:,} ₸",
                      "discount": f"−{discount:,} ₸", "total": f"{total:,} ₸"}
            for key, value in values.items():
                self.result_vars[key].set(value.replace(",", " "))
        except (ValueError, KeyError):
            self.result_vars["days"].set("—")
            for key in ("base", "extras", "discount", "total"):
                self.result_vars[key].set("0 ₸")

    def validate_client(self):
        data = {k: v.get().strip() for k, v in self.client_vars.items()}
        required = ["client", "iin", "phone", "license", "age", "experience"]
        if any(not data[k] for k in required):
            raise ValueError("Заполните все обязательные поля клиента.")
        if len(data["iin"]) != 12 or not data["iin"].isdigit():
            raise ValueError("ИИН должен содержать ровно 12 цифр.")
        if not data["phone"]:
            raise ValueError("Укажите номер телефона.")
        try:
            age, exp = int(data["age"]), int(data["experience"])
        except ValueError:
            raise ValueError("Возраст и стаж должны быть целыми числами.")
        if age < 21:
            raise ValueError("Клиент должен быть не младше 21 года.")
        if exp < 2:
            raise ValueError("Водительский стаж должен быть не менее 2 лет.")
        return data

    def create_order(self):
        try:
            client = self.validate_client()
            start, end, days = self.rental_period()
            car = self.car_for_form()
            if not car or car["status"] != "Свободен":
                raise ValueError("Выберите автомобиль со статусом «Свободен».")
            days, base, extras, discount, total, rate = self.calculate_values()
        except (ValueError, KeyError) as exc:
            messagebox.showerror("Проверка данных", str(exc))
            return
        selected_services = [name for name, var in self.service_vars.items() if var.get()]
        order = {"id": str(self.next_id), **client, "brand": car["brand"], "model": car["model"],
                 "plate": car["plate"], "start": start.isoformat(), "end": end.isoformat(),
                 "days": str(days), "base": str(base), "services": "; ".join(selected_services),
                 "discount": str(discount), "total": str(total), "status": "Активен",
                 "actual_return": "", "fine": "0"}
        self.orders.append(order)
        car["status"] = "Арендован"
        self.next_id += 1
        self.save_all()
        self.refresh_all()
        messagebox.showinfo("Успешно", f"Аренда оформлена. Итоговая сумма: {total:,} ₸".replace(",", " "))
        self.clear_form()

    def clear_form(self):
        for var in self.client_vars.values():
            var.set("")
        for var in self.service_vars.values():
            var.set(False)
        self.brand_var.set("")
        self.model_var.set("")
        self.class_var.set("")
        self.trans_var.set("")
        self.car_var.set("")
        self.start_var.set(date.today().isoformat())
        self.end_var.set(date.today().isoformat())
        self.update_car_choices()
        self.calculate()

    def refresh_all(self):
        brands = sorted({c["brand"] for c in self.cars})
        self.brand_cb["values"] = brands
        self.filter_brand_cb["values"] = ["Все"] + brands
        self.update_car_choices()
        self.refresh_orders()
        self.refresh_catalog()

    def refresh_orders(self):
        if not hasattr(self, "order_tree"):
            return
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        query = self.search_var.get().strip().lower()
        for o in self.orders:
            car = next((c for c in self.cars if c["plate"] == o["plate"]), {})
            if query and query not in o["client"].lower() and query not in o["plate"].lower():
                continue
            if self.filter_brand.get() != "Все" and o["brand"] != self.filter_brand.get():
                continue
            if self.filter_class.get() != "Все" and car.get("car_class") != self.filter_class.get():
                continue
            if self.filter_status.get() != "Все" and o["status"] != self.filter_status.get():
                continue
            self.order_tree.insert("", "end", iid=o["id"], values=(
                o["client"], f'{o["brand"]} {o["model"]}', o["plate"], o["start"], o["end"],
                o["days"], f'{int(o["total"]):,} ₸'.replace(",", " "), o["status"]))

    def refresh_catalog(self):
        for item in self.car_tree.get_children():
            self.car_tree.delete(item)
        for c in self.cars:
            self.car_tree.insert("", "end", values=(c["brand"], c["model"], c["plate"], c["year"],
                c["color"], f'{int(c["price"]):,} ₸'.replace(",", " "), c["car_class"],
                c["transmission"], c["status"]))

    def reset_filters(self):
        self.search_var.set("")
        self.filter_brand.set("Все")
        self.filter_class.set("Все")
        self.filter_status.set("Все")
        self.refresh_orders()

    def order_selected(self, event=None):
        selected = self.order_tree.selection()
        self.selected_order_id = selected[0] if selected else None

    def selected_order(self):
        if not self.selected_order_id:
            selected = self.order_tree.selection()
            if selected:
                self.selected_order_id = selected[0]
        return next((o for o in self.orders if o["id"] == self.selected_order_id), None)

    def return_car(self):
        order = self.selected_order()
        if not order:
            messagebox.showerror("Возврат", "Выберите заказ в таблице.")
            return
        if order["status"] != "Активен":
            messagebox.showerror("Возврат", "Возврат уже оформлен или заказ не активен.")
            return
        today = date.today()
        planned = datetime.strptime(order["end"], "%Y-%m-%d").date()
        late_days = max(0, (today - planned).days)
        fine = 0
        if late_days:
            car = next(c for c in self.cars if c["plate"] == order["plate"])
            fine = late_days * round(int(car["price"]) * 1.5)
            order["fine"] = str(fine)
            order["total"] = str(int(order["total"]) + fine)
            messagebox.showwarning("Просрочка аренды",
                f"Просрочка: {late_days} дн.\nШтраф: {fine:,} ₸ (150% суточной стоимости за день).".replace(",", " "))
        order["actual_return"] = today.isoformat()
        order["status"] = "Завершён"
        car = next((c for c in self.cars if c["plate"] == order["plate"]), None)
        if car:
            car["status"] = "Свободен"
        self.save_all()
        self.refresh_all()
        messagebox.showinfo("Возврат", "Автомобиль возвращён. Заказ завершён.")

    def cancel_order(self):
        order = self.selected_order()
        if not order:
            messagebox.showerror("Отмена", "Выберите заказ.")
            return
        if order["status"] != "Активен":
            messagebox.showerror("Отмена", "Можно отменить только активный заказ.")
            return
        order["status"] = "Отменён"
        car = next((c for c in self.cars if c["plate"] == order["plate"]), None)
        if car:
            car["status"] = "Свободен"
        self.save_all()
        self.refresh_all()

    def delete_order(self):
        order = self.selected_order()
        if not order:
            messagebox.showerror("Удаление", "Выберите запись.")
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            if order["status"] == "Активен":
                car = next((c for c in self.cars if c["plate"] == order["plate"]), None)
                if car:
                    car["status"] = "Свободен"
            self.orders.remove(order)
            self.selected_order_id = None
            self.save_all()
            self.refresh_all()

    def order_details(self):
        order = self.selected_order()
        if not order:
            messagebox.showerror("Подробности", "Выберите заказ.")
            return
        win = tk.Toplevel(self.root)
        win.title(f"Заказ №{order['id']}")
        win.geometry("450x520")
        frame = ttk.Frame(win, padding=15)
        frame.pack(fill="both", expand=True)
        for key, label in [("client", "Клиент"), ("iin", "ИИН"), ("phone", "Телефон"),
                           ("license", "Водительское удостоверение"), ("age", "Возраст"),
                           ("experience", "Стаж"), ("brand", "Марка"), ("model", "Модель"),
                           ("plate", "Госномер"), ("start", "Дата начала"), ("end", "Дата возврата"),
                           ("actual_return", "Фактический возврат"), ("days", "Дней"),
                           ("services", "Услуги"), ("discount", "Скидка"), ("fine", "Штраф"),
                           ("total", "Итоговая сумма"), ("status", "Статус")]:
            ttk.Label(frame, text=f"{label}: {order.get(key, '')}").pack(anchor="w", pady=3)

    def edit_order(self):
        order = self.selected_order()
        if not order:
            messagebox.showerror("Изменение", "Выберите заказ.")
            return
        if order["status"] != "Активен":
            messagebox.showerror("Изменение", "Изменять можно только активный заказ.")
            return
        win = tk.Toplevel(self.root)
        win.title("Изменение заказа")
        win.geometry("360x200")
        start_var, end_var = tk.StringVar(value=order["start"]), tk.StringVar(value=order["end"])
        ttk.Label(win, text="Новая дата начала (ГГГГ-ММ-ДД)").pack(pady=(12, 2))
        ttk.Entry(win, textvariable=start_var).pack()
        ttk.Label(win, text="Новая дата возврата (ГГГГ-ММ-ДД)").pack(pady=(8, 2))
        ttk.Entry(win, textvariable=end_var).pack()

        def save_edit():
            try:
                start = datetime.strptime(start_var.get(), "%Y-%m-%d").date()
                end = datetime.strptime(end_var.get(), "%Y-%m-%d").date()
                if start < date.today() or end <= start:
                    raise ValueError("Проверьте даты: начало не в прошлом, возврат позже начала.")
                days = (end - start).days
                car = next(c for c in self.cars if c["plate"] == order["plate"])
                base = days * int(car["price"])
                services = [s.strip() for s in order["services"].split(";") if s.strip()]
                extras = sum(self.service_prices.get(s, 0) for s in services) * days
                rate = 0.15 if days >= 30 else 0.10 if days >= 14 else 0.05 if days >= 7 else 0
                discount = round((base + extras) * rate)
                order.update(start=start.isoformat(), end=end.isoformat(), days=str(days),
                             base=str(base), discount=str(discount),
                             total=str(base + extras - discount))
                self.save_all()
                self.refresh_all()
                win.destroy()
            except (ValueError, StopIteration) as exc:
                messagebox.showerror("Ошибка", str(exc), parent=win)
        ttk.Button(win, text="Сохранить изменения", command=save_edit).pack(pady=12)

    def on_close(self):
        self.save_all()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = RentalApp(root)
    root.mainloop()
