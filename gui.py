
import os
from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

import core

if os.path.exists(core.dataFile:
    transactions, skipped = core.loadTransactions()
    startMessage = f"Loaded {len(transactions)} records, skipped {skipped} bad row(s)."
else:
    transactions = []
    startMessage = "No saved data found, starting a new file."
budgets = core.loadBudgets()

editingId = None  # None means the form is adding, not editing
shown = []
sortField = ""
sortDescending = False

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
    global editingId
    editingId = None
    dateVar.set(str(date.today()))
    kindVar.set("expense")
    categoryVar.set("Food")
    amountVar.set("")
    descriptionVar.set("")

def addClicked():
    try:
        t = core.addTransaction(transactions, dateVar.get(), kindVar.get(), categoryVar.get(),
                                 amountVar.get(), descriptionVar.get())
    except ValueError as error:
        messagebox.showerror("Error", str(error))
        return
    clearForm()
    show(core.newestFirst(transactions))
    statusVar.set(f"Added ID {t['id']}.")
def save_changesClicked():
    if editingId is None:
        messagebox.showinfo("Edit", "Select a row and click 'Edit selected' first.")        
        return
    try:
        core.editTransaction(transactions, editingId, dateVar.get(), kindVar.get(),
                              categoryVar.get(), amountVar.get(), descriptionVar.get())
    except ValueError as error:
        messagebox.showerror("Error", str(error))
        return
    statusVar.set(f"Updated ID {editingId}.")
    clearForm()
    show(core.newestFirst(transactions))

def searchClicked():
    global sortField
    try:
        results = core.search(transactions, filterCategory.get(), filterKind.get(), filterMonth.get().strip())
    except ValueError as error:
        messagebox.showerror("Error", str(error))
        return
    sortField = ""
    show(results)
    if results:
        statusVar.set(f"Found {len(results)} matching transactions.")
    else:
        statusVar.set("No matching transactions.")


        def clearFilterClicked():
    global sortField
    filterCategory.set("")
    filterKind.set("")
    filterMonth.set("")
    sortField = ""
    show(core.newest_first(transactions))
    statusVar.set("Showing all transactions.")

def sort_by(field):
    global sortField, sortDescending
    if sortField == field:
        sortDescending = not sortDescending
    else:
        sortDescending = False
    sortField = field
    show(core.sort_transactions(shown, field, sortDescending))
    for column in ["date", "amount", "category"]:
        heading = column.capitalize()
        if column == field and sortDescending:
            heading += " ▼"
        elif column == field:
            heading += " ▲"
        table.heading(column, text=heading)

        def editSelectedClicked():
    global editingId
    selected = table.selection()
    if not selected:
        messagebox.showinfo("Edit", "Select a row first.")
        return
    t = core.findTransaction(transactions, selected[0])
    editingId = t["id"]
    dateVar.set(t["date"])
    kindVar.set(t["kind"])
    categoryVar.set(t["category"])
    amountVar.set(f"{t['amount']:.2f}")
    descriptionVar.set(t["description"])
    statusVar.set(f"Editing ID {t['id']}; change fields and click 'Save changes'.")

def delete_selected_clicked():
    selected = table.selection()
    if not selected:
        messagebox.showinfo("Delete", "Select a row first.")
        return
    t = core.findTransaction(transactions, selected[0])
    if messagebox.askyesno("Delete", f"Delete ID {t['id']} ({t['category']} £{t['amount']:.2f})?"):
        core.deleteTransaction(transactions, t["id"])
        show(core.newestFirst(transactions))
        statusVar.set(f"Deleted ID {t['id']}.")
    else:
        statusVar.set("Delete cancelled.")

def showSummary(month, output):
    try:
        result = core.monthlySummary(transactions, month)


    except ValueError as error:
        messagebox.showerror("Error", str(error))

        return
    text = f"Summary for {month}\n\n"
    text += f"Income:   £{result['income']:.2f}\n"

    text += f"Expenses: £{result['expenses']:.2f}\n"

    text += f"Balance:  £{result['balance']:.2f}\n\n"
    if result["by_category"]:
        text += "Expenses by category:\n"

        for category in sorted(result["byCategory"]):
            text += f"  {category:13} £{result['byCategory'][category]:.2f}\n"
    else:
        text += "No expenses this month.\n"
    for category, over in core.overBudget(transactions, budgets, month):
        text += f"{category} over budget by £{over:.2f}\n"
    output.configure(state="normal")
    output.delete("1.0", "end")
    output.insert("1.0", text)
    output.configure(state="disabled"). 
