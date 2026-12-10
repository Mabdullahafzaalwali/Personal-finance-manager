import os
from datetime import date

import core

# ---------------------------------------------------------------------------
# Personal Finance Tracker - text / command-line front end.
#
# This is the terminal version of the app. It only collects input and shows
# results; all the real logic (validation, saving, loading, summaries, budgets)
# lives in core.py, which is shared with the graphical version (gui.py).
# ---------------------------------------------------------------------------


def ask(prompt):
    """Read a line of input, stripped of surrounding spaces."""
    return input(prompt).strip()


def pause():
    input("\nPress Enter to continue...")


def printTransactions(items):
    """Print a list of transactions as a simple aligned table."""
    if not items:
        print("\n(no transactions to show)")
        return
    print()
    print(f"{'ID':<4} {'Date':<12} {'Kind':<8} {'Category':<13} "
          f"{'Amount':>10}  Description")
    print("-" * 70)
    for t in items:
        print(f"{t['id']:<4} {t['date']:<12} {t['kind']:<8} "
              f"{t['category']:<13} {'£' + format(t['amount'], '.2f'):>10}  "
              f"{t['description']}")


def addTransaction(transactions):
    print("\n--- Add a transaction ---")
    dateText = ask(f"Date (YYYY-MM-DD) [default {date.today()}]: ") or str(date.today())
    kind = ask("Kind (income/expense): ")
    print("Categories: " + ", ".join(core.spendingCategories))
    category = ask("Category: ")
    amount = ask("Amount (£): ")
    description = ask("Description (optional): ")
    try:
        t = core.addTransaction(transactions, dateText, kind, category, amount, description)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    print(f"\nAdded transaction ID {t['id']}.")


def viewTransactions(transactions):
    print("\n--- All transactions (newest first) ---")
    printTransactions(core.newestFirst(transactions))


def searchTransactions(transactions):
    print("\n--- Search (leave a field blank to ignore it) ---")
    category = ask("Category: ")
    kind = ask("Kind (income/expense): ")
    month = ask("Month (YYYY-MM): ")
    try:
        results = core.search(transactions, category, kind, month)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    print(f"\nFound {len(results)} matching transaction(s).")
    printTransactions(results)


def sortTransactions(transactions):
    print("\n--- Sort ---")
    field = ask("Sort by (date/amount/category): ").lower()
    order = ask("Order (asc/desc) [default asc]: ").lower()
    descending = order.startswith("d")
    try:
        results = core.sortTransactions(core.newestFirst(transactions), field, descending)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    printTransactions(results)


def editTransaction(transactions):
    print("\n--- Edit a transaction ---")
    txId = ask("ID to edit: ")
    try:
        t = core.findTransaction(transactions, txId)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    print("Leave a field blank to keep its current value.")
    dateText = ask(f"Date [{t['date']}]: ") or t["date"]
    kind = ask(f"Kind [{t['kind']}]: ") or t["kind"]
    category = ask(f"Category [{t['category']}]: ") or t["category"]
    amount = ask(f"Amount [{t['amount']:.2f}]: ") or t["amount"]
    description = ask(f"Description [{t['description']}]: ") or t["description"]
    try:
        core.editTransaction(transactions, txId, dateText, kind, category, amount, description)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    print(f"\nUpdated transaction ID {txId}.")


def deleteTransaction(transactions):
    print("\n--- Delete a transaction ---")
    txId = ask("ID to delete: ")
    try:
        t = core.findTransaction(transactions, txId)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    confirm = ask(f"Delete ID {t['id']} ({t['category']} £{t['amount']:.2f})? (y/n): ")
    if confirm.lower() in ("y", "yes"):
        core.deleteTransaction(transactions, t["id"])
        print(f"\nDeleted transaction ID {t['id']}.")
    else:
        print("\nDelete cancelled.")


def monthlySummary(transactions, budgets):
    print("\n--- Monthly summary ---")
    month = ask(f"Month (YYYY-MM) [default {str(date.today())[:7]}]: ") or str(date.today())[:7]
    try:
        result = core.monthlySummary(transactions, month)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    print(f"\nSummary for {month}")
    print(f"  Income:   £{result['income']:.2f}")
    print(f"  Expenses: £{result['expenses']:.2f}")
    print(f"  Balance:  £{result['balance']:.2f}")
    if result["byCategory"]:
        print("\n  Expenses by category:")
        for category in sorted(result["byCategory"]):
            print(f"    {category:<13} £{result['byCategory'][category]:.2f}")
    else:
        print("\n  No expenses this month.")
    # Over-budget warning (FR10).
    if budgets:
        over = core.overBudget(transactions, budgets, month)
        if over:
            print("\n  Over budget:")
            for category, amount in over:
                print(f"    {category:<13} over by £{amount:.2f}")


def manageBudgets(budgets):
    print("\n--- Set a monthly budget ---")
    print("Categories: " + ", ".join(core.spendingCategories))
    category = ask("Category: ")
    limit = ask("Monthly limit (£): ")
    try:
        core.setBudget(budgets, category, limit)
    except ValueError as error:
        print(f"\nError: {error}")
        return
    try:
        core.saveBudgets(budgets)
    except OSError as error:
        print(f"\nBudget set, but could not save: {error}")
        return
    print(f"\nBudget for {core.validateCategory(category)} saved.")


def save(transactions):
    try:
        core.saveTransactions(transactions)
    except OSError as error:
        print(f"\nError: could not save: {error}")
        return
    print(f"\nSaved {len(transactions)} record(s) to {core.transactionsFile}.")


MENU = """
===== Personal Finance Tracker (text version) =====
 1. Add a transaction
 2. View all transactions
 3. Search transactions
 4. Sort transactions
 5. Edit a transaction
 6. Delete a transaction
 7. Monthly summary
 8. Set a monthly budget
 9. Save to file
 0. Quit
"""


def main():
    # Load saved data at start-up (FR9), or start empty if nothing is there.
    if os.path.exists(core.transactionsFile):
        transactions, skipped = core.loadTransactions()
        print(f"Loaded {len(transactions)} record(s), skipped {skipped} bad row(s).")
    else:
        transactions = []
        print("No saved data found, starting a new file.")

    budgets = core.loadBudgets()

    while True:
        print(MENU)
        choice = ask("Choose an option: ")
        if choice == "1":
            addTransaction(transactions)
        elif choice == "2":
            viewTransactions(transactions)
        elif choice == "3":
            searchTransactions(transactions)
        elif choice == "4":
            sortTransactions(transactions)
        elif choice == "5":
            editTransaction(transactions)
        elif choice == "6":
            deleteTransaction(transactions)
        elif choice == "7":
            monthlySummary(transactions, budgets)
        elif choice == "8":
            manageBudgets(budgets)
        elif choice == "9":
            save(transactions)
        elif choice == "0":
            answer = ask("Save before quitting? (y/n): ")
            if answer.lower() in ("y", "yes"):
                save(transactions)
            print("Goodbye.")
            break
        else:
            print("\nPlease choose a number from the menu.")
            continue
        pause()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")
