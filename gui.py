import os
from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

import core

if os.path.exists(core.transactionsFile):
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
    for row in table.get_children():
        table.delete(row)
    for t in items:
        # The row's iid is the transaction id, so a selected row gives the id back.
        table.insert("", "end", iid=str(t["id"]), values=(
            t["id"], t["date"], t["kind"], t["category"], f"£{t['amount']:.2f}", t["description"]))

def clearForm():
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

def saveChangesClicked():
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
    show(core.newestFirst(transactions))
    statusVar.set("Showing all transactions.")

def sortBy(field):
    global sortField, sortDescending
    if sortField == field:
        sortDescending = not sortDescending
    else:
        sortDescending = False
    sortField = field
    show(core.sortTransactions(shown, field, sortDescending))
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

def deleteSelectedClicked():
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
    if result["byCategory"]:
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
    output.configure(state="disabled")

def summaryClicked():
    window = tk.Toplevel(root)
    window.title("Monthly summary")
    monthVar = tk.StringVar(value=str(date.today())[:7])
    ttk.Label(window, text="Month (YYYY-MM)").grid(row=0, column=0, padx=6, pady=6)
    ttk.Entry(window, textvariable=monthVar, width=10).grid(row=0, column=1, padx=6, pady=6)
    output = tk.Text(window, width=40, height=14, state="disabled")
    output.grid(row=2, column=0, columnspan=2, padx=6, pady=6)
    ttk.Button(window, text="Show", command=lambda: showSummary(monthVar.get().strip(), output)).grid(
        row=1, column=0, columnspan=2)
    showSummary(monthVar.get().strip(), output)

def setBudget(category, limit, window):
    try:
        core.setBudget(budgets, category, limit)
    except ValueError as error:
        messagebox.showerror("Error", str(error))
        return
    statusVar.set(f"Budget set: {category} £{float(limit):.2f} per month.")
    window.destroy()

def budgetClicked():
    window = tk.Toplevel(root)
    window.title("Set budget")
    categoryBox = ttk.Combobox(window, values=list(core.spendingCategories), state="readonly", width=13)
    categoryBox.set("Food")
    limitEntry = ttk.Entry(window, width=13)
    ttk.Label(window, text="Category").grid(row=0, column=0, padx=6, pady=6)
    categoryBox.grid(row=0, column=1, padx=6, pady=6)
    ttk.Label(window, text="Monthly limit (£)").grid(row=1, column=0, padx=6, pady=6)
    limitEntry.grid(row=1, column=1, padx=6, pady=6)
    ttk.Button(window, text="Set", command=lambda: setBudget(categoryBox.get(), limitEntry.get(), window)).grid(
        row=2, column=0, columnspan=2, pady=6)

def saveClicked():
    try:
        core.saveTransactions(transactions)
        core.saveBudgets(budgets)
    except OSError as error:
        messagebox.showerror("Error", f"Could not save: {error}")
        return
    statusVar.set(f"Saved {len(transactions)} records to {core.transactionsFile}.")

def onClose():
    answer = messagebox.askyesnocancel("Quit", "Save before closing?")
    if answer is None:
        return
    if answer:
        saveClicked()
    root.destroy()

root = tk.Tk()
root.title("Personal Finance Tracker")
root.protocol("WM_DELETE_WINDOW", onClose)
root.columnconfigure(0, weight=1)
root.rowconfigure(2, weight=1)

form = ttk.LabelFrame(root, text="Add / edit transaction")
form.grid(row=0, column=0, sticky="ew", padx=8, pady=4)
dateVar = tk.StringVar(value=str(date.today()))
kindVar = tk.StringVar(value="expense")
categoryVar = tk.StringVar(value="Food")
amountVar = tk.StringVar()
descriptionVar = tk.StringVar()
ttk.Label(form, text="Date (YYYY-MM-DD)").grid(row=0, column=0, padx=4, pady=2)
ttk.Entry(form, textvariable=dateVar, width=14).grid(row=0, column=1, padx=4, pady=2)
ttk.Label(form, text="Kind").grid(row=0, column=2, padx=4, pady=2)
ttk.Combobox(form, textvariable=kindVar, values=list(core.moneyDirections), state="readonly", width=10).grid(row=0, column=3, padx=4, pady=2)
ttk.Label(form, text="Category").grid(row=0, column=4, padx=4, pady=2)
ttk.Combobox(form, textvariable=categoryVar, values=list(core.spendingCategories), state="readonly", width=13).grid(row=0, column=5, padx=4, pady=2)
ttk.Label(form, text="Amount (£)").grid(row=1, column=0, padx=4, pady=2)
ttk.Entry(form, textvariable=amountVar, width=14).grid(row=1, column=1, padx=4, pady=2)
ttk.Label(form, text="Description").grid(row=1, column=2, padx=4, pady=2)
ttk.Entry(form, textvariable=descriptionVar, width=40).grid(row=1, column=3, columnspan=3, padx=4, pady=2, sticky="w")
ttk.Button(form, text="Add", command=addClicked).grid(row=0, column=6, padx=4, pady=2)
ttk.Button(form, text="Save changes", command=saveChangesClicked).grid(row=1, column=6, padx=4, pady=2)

searchBar = ttk.LabelFrame(root, text="Search")
searchBar.grid(row=1, column=0, sticky="ew", padx=8, pady=4)
filterCategory = tk.StringVar()
filterKind = tk.StringVar()
filterMonth = tk.StringVar()
ttk.Label(searchBar, text="Category").grid(row=0, column=0, padx=4, pady=4)
ttk.Combobox(searchBar, textvariable=filterCategory, values=[""] + list(core.spendingCategories), state="readonly", width=13).grid(row=0, column=1, padx=4, pady=4)
ttk.Label(searchBar, text="Kind").grid(row=0, column=2, padx=4, pady=4)
ttk.Combobox(searchBar, textvariable=filterKind, values=[""] + list(core.moneyDirections), state="readonly", width=10).grid(row=0, column=3, padx=4, pady=4)
ttk.Label(searchBar, text="Month (YYYY-MM)").grid(row=0, column=4, padx=4, pady=4)
ttk.Entry(searchBar, textvariable=filterMonth, width=10).grid(row=0, column=5, padx=4, pady=4)
ttk.Button(searchBar, text="Search", command=searchClicked).grid(row=0, column=6, padx=4, pady=4)
ttk.Button(searchBar, text="Clear", command=clearFilterClicked).grid(row=0, column=7, padx=4, pady=4)

tableFrame = ttk.Frame(root)
tableFrame.grid(row=2, column=0, sticky="nsew", padx=8, pady=4)
tableFrame.columnconfigure(0, weight=1)
tableFrame.rowconfigure(0, weight=1)
table = ttk.Treeview(tableFrame, columns=["id", "date", "kind", "category", "amount", "description"],
                     show="headings", height=12)
table.heading("id", text="ID")
table.heading("date", text="Date", command=lambda: sortBy("date"))
table.heading("kind", text="Kind")
table.heading("category", text="Category", command=lambda: sortBy("category"))
table.heading("amount", text="Amount", command=lambda: sortBy("amount"))
table.heading("description", text="Description")
table.column("id", width=40)
table.column("date", width=90)
table.column("kind", width=70)
table.column("category", width=110)
table.column("amount", width=90, anchor="e")
table.column("description", width=220)
table.grid(row=0, column=0, sticky="nsew")
scrollbar = ttk.Scrollbar(tableFrame, orient="vertical", command=table.yview)
table.configure(yscrollcommand=scrollbar.set)
scrollbar.grid(row=0, column=1, sticky="ns")

buttons = ttk.Frame(root)
buttons.grid(row=3, column=0, sticky="ew", padx=8, pady=4)
ttk.Button(buttons, text="Edit selected", command=editSelectedClicked).grid(row=0, column=0, padx=4)
ttk.Button(buttons, text="Delete selected", command=deleteSelectedClicked).grid(row=0, column=1, padx=4)
ttk.Button(buttons, text="Monthly summary", command=summaryClicked).grid(row=0, column=2, padx=4)
ttk.Button(buttons, text="Set budget", command=budgetClicked).grid(row=0, column=3, padx=4)
ttk.Button(buttons, text="Save", command=saveClicked).grid(row=0, column=4, padx=4)

statusVar = tk.StringVar(value=startMessage)
ttk.Label(root, textvariable=statusVar, relief="sunken", anchor="w").grid(row=4, column=0, sticky="ew", padx=8, pady=(0, 6))

show(core.newestFirst(transactions))
root.mainloop()
