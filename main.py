import heapq
import sqlite3
from datetime import date

import pandas as pd


class ExpenseTracker:
    def __init__(self):
        self.con = sqlite3.connect("expenses.db")
        self.con.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY,
                day TEXT,
                category TEXT,
                amount REAL
            )
        """)

    def add_expense(self, category, amount):
        self.con.execute(
            "INSERT INTO expenses (day, category, amount) VALUES (?, ?, ?)",
            (str(date.today()), category, amount)
        )
        self.con.commit()

    def get_all(self):
        return self.con.execute("SELECT * FROM expenses").fetchall()

    def search(self, category):
        return self.con.execute(
            "SELECT * FROM expenses WHERE category = ?", (category,)
        ).fetchall()

    def delete(self, expense_id):
        cur = self.con.execute(
            "DELETE FROM expenses WHERE id = ?", (expense_id,)
        )
        self.con.commit()
        return cur.rowcount > 0

    def monthly_summary(self):
        data = pd.read_sql("SELECT * FROM expenses", self.con)
        if data.empty:
            print("No expenses yet")
            return
        data["month"] = data["day"].str[:7]
        print(data.groupby(["month", "category"])["amount"].sum())

    def top_five(self):
        # heapq finds the biggest ones without sorting everything
        return heapq.nlargest(5, self.get_all(), key=lambda row: row[3])


def show(rows):
    if not rows:
        print("Nothing found")
    for row in rows:
        print(row[0], row[1], row[2], "Rs", row[3])


def main():
    tracker = ExpenseTracker()

    while True:
        print("\n1.Add  2.Search  3.Delete  4.Monthly summary  5.Top 5  6.Exit")
        choice = input("Enter your choice: ")

        if choice == "1":
            category = input("Category: ").strip().lower()
            try:
                amount = float(input("Amount: "))
            except ValueError:
                print("Amount must be a number")
                continue
            if category == "" or amount <= 0:
                print("Enter a category and an amount above 0")
                continue
            tracker.add_expense(category, amount)
            print("Expense added")

        elif choice == "2":
            show(tracker.search(input("Category: ").strip().lower()))

        elif choice == "3":
            show(tracker.get_all())
            expense_id = input("ID to delete: ")
            if tracker.delete(expense_id):
                print("Deleted")
            else:
                print("ID not found")

        elif choice == "4":
            tracker.monthly_summary()

        elif choice == "5":
            show(tracker.top_five())

        elif choice == "6":
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
