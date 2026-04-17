
---

### 13. Car Rental System (Avtomobil Ijarasi Tizimi)

**main.py**

```python
import sqlite3
import time
from functools import wraps
import datetime

def timer_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"[DECORATOR] {func.__name__} — {end - start:.4f} soniya")
        return result
    return wrapper

class CarRental:
    def __init__(self, company_name="AutoRent"):
        self._company_name = company_name
        self._create_db()

    @property
    def company_name(self):
        return self._company_name

    @company_name.setter
    def company_name(self, value):
        if len(value.strip()) < 4:
            raise ValueError("Kompaniya nomi kamida 4 harfdan iborat bo'lishi kerak!")
        self._company_name = value
        print(f"Kompaniya nomi yangilandi: {value}")

    def _create_db(self):
        conn = sqlite3.connect("carrental.db")
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY,
            model TEXT NOT NULL,
            plate TEXT UNIQUE,
            status TEXT DEFAULT 'Available',
            daily_price REAL,
            rented_to TEXT,
            rent_date TEXT
        )''')
        conn.commit()
        conn.close()

    @timer_decorator
    def add_car(self, model, plate, daily_price):
        conn = sqlite3.connect("carrental.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO cars (model, plate, daily_price) VALUES (?, ?, ?)",
                       (model, plate, daily_price))
        conn.commit()
        conn.close()
        print(f"✅ Avtomobil qo'shildi: {model} ({plate})")

    @timer_decorator
    def rent_car(self, plate, customer_name):
        conn = sqlite3.connect("carrental.db")
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM cars WHERE plate = ?", (plate,))
        car = cursor.fetchone()
        if not car:
            print("❌ Bunday mashina topilmadi!")
            conn.close()
            return
        if car[0] == "Rented":
            print("❌ Mashina allaqachon ijaraga berilgan!")
            conn.close()
            return
        now = datetime.datetime.now().strftime("%Y-%m-%d")
        cursor.execute("UPDATE cars SET status='Rented', rented_to=?, rent_date=? WHERE plate=?", 
                       (customer_name, now, plate))
        conn.commit()
        conn.close()
        print(f"✅ {customer_name} ga {plate} mashina ijaraga berildi!")

    @timer_decorator
    def return_car(self, plate):
        conn = sqlite3.connect("carrental.db")
        cursor = conn.cursor()
        cursor.execute("UPDATE cars SET status='Available', rented_to=NULL, rent_date=NULL WHERE plate=?", (plate,))
        conn.commit()
        conn.close()
        print(f"✅ {plate} mashina qaytarildi.")

    @timer_decorator
    def show_cars(self):
        conn = sqlite3.connect("carrental.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cars")
        cars = cursor.fetchall()
        conn.close()
        print(f"\n=== {self.company_name} — Avtomobillar ===")
        if not cars:
            print("Hozircha mashinalar yo'q.")
            return
        for c in cars:
            print(f"ID:{c[0]} | Model: {c[1]:<20} | Davlat raqami: {c[2]:<10} | Holat: {c[3]:<10} | Kunlik narx: {c[4]} so'm")

    def info(self):
        print(f"\n🚗 {self.company_name} - Avtomobil Ijarasi")

if __name__ == "__main__":
    rental = CarRental()
    print("=== Car Rental System ===")
    while True:
        print("\n1. Mashina qo'shish\n2. Mashina ijaraga berish\n3. Mashinani qaytarish\n4. Barcha mashinalarni ko'rish\n5. Kompaniya nomini o'zgartirish\n6. Chiqish")
        choice = input("Tanlang (1-6): ").strip()
        if choice == "1":
            model = input("Model: ").strip()
            plate = input("Davlat raqami: ").strip()
            price = float(input("Kunlik narx (so'm): "))
            rental.add_car(model, plate, price)
        elif choice == "2":
            plate = input("Mashina davlat raqami: ").strip()
            customer = input("Mijoz ismi: ").strip()
            rental.rent_car(plate, customer)
        elif choice == "3":
            plate = input("Qaytariladigan mashina raqami: ").strip()
            rental.return_car(plate)
        elif choice == "4":
            rental.show_cars()
        elif choice == "5":
            new_name = input("Yangi kompaniya nomi: ").strip()
            try:
                rental.company_name = new_name
            except ValueError as e:
                print(e)
        elif choice == "6":
            print("Dastur tugadi!")
            break
        else:
            print("Noto'g'ri tanlov!")
