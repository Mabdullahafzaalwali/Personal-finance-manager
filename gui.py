
import os
from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

import core

if os.path.exists(core.DATA_FILE):
    transactions, skipped = core.loadTransactions()
    startMessage = f"Loaded {len(transactions)} records, skipped {skipped} bad row(s)."
else:
    transactions = []
    startMessage = "No saved data found, starting a new file."
budgets = core.loadBudgets()

editing_id = None  # None means the form is adding, not editing
shown = []
sort_field = ""
sort_descending = False

def show(items):
    global shown
    shown = items
    for row in table.getChildren():
        table.delete(row)
    for t in items:
        # The row's iid is the transaction id, so a selected row gives the id back.
        table.insert("", "end", iid=str(t["id"]), values=(
            t["id"], t["date"], t["kind"], t["category"], f"£{t['amount']:.2f}", t["description"]))

def clear_form():
    global editing_id
    editing_id = None
    dateVar.set(str(date.today()))
    kindVar.set("expense")
    categoryVar.set("Food")
    amountVar.set("")
    descriptionVar.set("")

def add_clicked():
    try:
        t = core.add_transaction(transactions, dateVar.get(), kindVar.get(), categoryVar.get(),
                                 amountVar.get(), descriptionVar.get())
    except ValueError as error:
        messagebox.showerror("Error", str(error))
        return
    clear_form()
    show(core.newest_first(transactions))
    statusVar.set(f"Added ID {t['id']}.")