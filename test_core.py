
import os
import time
from datetime import date, timedelta

import core

# A date safely in the past for normal  cases. Boundary tests work out today and tomorrow instead.
pastDate = "2026-11-20"
TODAY = str(date.today()) 

TOMORROW = str(date.today() + timedelta(days=1))


TEST_FILE = "test_temp.csv"


def fails(function, *values):

    # True if calling the function with these values raise a ValueEror.
    try:
        function(*values)
    except ValueError:
        return True
    return False

def testT01AddNormal():

    transactions = []

    t = core.addTransaction(transactions, pastDate, "expense", "Food", "12.50", "Lunch")

    assert t["id"] == 1
    assert len(transactions) == 1
    assert t["amount"] == 12.50

def testT02AddBoundaryAmounts():
    transactions = []
    core.addTransaction(transactions, pastDate, "expense", "Food", "0.01", "min")

    core.addTransaction(transactions, pastDate, "income", "Salary", "1000000.00", "max")
    assert len(transactions) == 2

def testT03AddBoundaryDates():
    transactions = []
    core.addTransaction(transactions, "2000-01-01", "expense", "Food", "5.00", "earliest")

    core.addTransaction(transactions, TODAY, "expense", "Food", "5.00", "today")
    assert len(transactions) == 2

def testT04AddInvalidAmounts():
    transactions = []
    for bad in ["abc", "0", "-5", "10.999", "nan", "inf"]:

        assert fails(core.addTransaction, transactions, pastDate, "expense", "Food", bad, "x")
    assert len(transactions) == 0

def testT05AddInvalidDates():
    for bad in ["24/11/2026", "2026-02-30", TOMORROW]:

        assert fails(core.addTransaction, [], bad, "expens", "Food", "5.00", "x")

def testT06AddInvalidCategoryAndDescription():
    assert fails(core.addTransaction, [], pastDate, "expense", "Pets", "5.00", "x")

    assert fails(core.addTransaction, [], pastDate, "expense", "Food", "5.00", "x" * 51)

def testT07ViewNewestFirst():
    transactions = []
    core.addTransaction(transactions, "2026-11-01", "expense", "Food", "1.00", "a")

    core.addTransaction(transactions, "2026-11-20", "expense", "Food", "2.00", "b")

    core.addTransaction(transactions, "2026-11-10", "expense", "Food", "3.00", "c")
    dates = [t["date"] for t in core.newestFirst(transactions)]
    assert dates == ["2026-11-20", "2026-11-10", "2026-11-01"]


def testT08ViewEmpty():
    assert core.newestFirst([]) == []

def makeSearchData():
    transactions = []
    core.addTransaction(transactions, "2026-11-05", "expense", "Food", "10.00", "nov food")
    core.addTransaction(transactions, "2026-10-05", "expense", "Food", "20.00", "oct food")
    core.addTransaction(transactions, "2026-11-06", "expense", "Transport", "3.00", "nov bus")
    return transactions

def testT09SearchCategoryAndMonth():
    results = core.search(makeSearchData(), category="Food", month="2026-11")
    assert len(results) == 1
    assert results[0]["category"] == "Food"
    assert results[0]["date"].startswith("2026-11")

def testT10SearchBoundaries():
    transactions = makeSearchData()
    assert core.search(transactions) == core.newestFirst(transactions)
    assert core.search(transactions, category="Rent") == []

def testT11SearchInvalidMonth():
    assert fails(core.search, makeSearchData(), "", "", "Nov 2026")

def testT12SortAmountDescending():
    transactions = []
    for amount in ["5.00", "20.00", "1.50"]:
        core.addTransaction(transactions, pastDate, "expense", "Food", amount, "x")
    amounts = [t["amount"] for t in core.sortTransactions(transactions, "amount", True)]
    assert amounts == [20.00, 5.00, 1.50]

def testT13SortBoundaries():
    assert core.sortTransactions([], "amount") == []
    transactions = []
    core.addTransaction(transactions, pastDate, "expense", "Food", "5.00", "one")
    assert len(core.sortTransactions(transactions, "amount")) == 1

    core.addTransaction(transactions, pastDate, "expense", "Food", "5.00", "two")

    assert len(core.sortTransactions(transactions, "amount")) == 2


def testT14SortInvalidField():
    assert fails(core.sortTransactions, [], "colour")

def testT15EditNormal():
    transactions = []
    core.addTransaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    core.addTransaction(transactions, pastDate, "expense", "Transport", "3.00", "b")

    core.editTransaction(transactions, 1, pastDate, "expense", "Food", "20.00", "a")

    assert core.findTransaction(transactions, 1)["amount"] == 20.00

    assert core.findTransaction(transactions, 2)["amount"] == 3.00

def testT16EditInvalid():
    transactions = []
    core.addTransaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    assert fails(core.editTransaction, transactions, 999, pastDate, "expense", "Food", "5.00", "a")

    assert fails(core.editTransaction, transactions, 1, pastDate, "expense", "Pets", "-1", "a")

    assert core.findTransaction(transactions, 1)["amount"] == 10.00

    assert core.findTransaction(transactions, 1)["category"] == "Food"

def testT17DeleteNormal():
    transactions = []
    core.addTransaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    core.addTransaction(transactions, pastDate, "expense", "Transport", "3.00", "b")

    core.deleteTransaction(transactions, 2)

    assert len(transactions) == 1

    assert fails(core.findTransaction, transactions, 2)

def testT18DeleteInvalid():   #invalid test case for delete transaction.
    transactions = []
    core.addTransaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    assert fails(core.deleteTransaction, transactions, 999)

    assert len(transactions) == 1

def testT19SummaryNormal():   
    transactions = []
    core.addTransaction(transactions, pastDate, "income", "Salary", "1000.00", "pay")

    core.addTransaction(transactions, pastDate, "expense", "Food", "250.00", "food")

    core.addTransaction(transactions, pastDate, "expense", "Transport", "50.00", "bus")

    result = core.monthlySummary(transactions, pastDate[:7])
    assert result["income"] == 1000.00

    assert result["expenses"] == 300.00
    assert result["balance"] == 700.00
    assert result["byCategory"] == {"Food": 250.00, "Transport": 50.00}

def testT20SummaryEmptyMonth(): #summary for a month with no transactions..
    result = core.monthlySummary([], "2020-01")
    assert result == {"income": 0, "expenses": 0, "balance": 0, "byCategory": {}}

def testT21SummaryMonthBoundary():
    transactions = []
    core.addTransaction(transactions, "2026-10-31", "expense", "Food", "10.00", "in month")

    core.addTransaction(transactions, "2026-11-01", "expense", "Food", "99.00", "next month")

    result = core.monthlySummary(transactions, "2026-10")
    assert result["expenses"] == 10.00
    assert result["byCategory"] == {"Food": 10.00}



def testT22SaveLoadRoundTrip():
    original = []
    for day in range(1, 21):
        if day % 5 == 0:
            core.addTransaction(original, f"2026-11-{day:02d}", "income", "Salary", f"{day}.50", f"item {day}")
        else:
            core.addTransaction(original, f"2026-11-{day:02d}", "expense", "Food", f"{day}.50", f"item {day}")
    core.saveTransactions(original, TEST_FILE)
    loaded, skipped = core.loadTransactions(TEST_FILE)
    os.remove(TEST_FILE)
    assert skipped == 0
    assert loaded == original

def testT23LoadMissingFile():
    transactions, skipped = core.loadTransactions("this_file_does_not_exist.csv")
    assert transactions == []
    assert skipped == 0

def testT24LoadSkipsBadRows():
    with open(TEST_FILE, "w", encoding="utf-8") as f:
        f.write("id,date,kind,category,amount,description\n")
        for i in range(1, 11):
            f.write(f"{i},2026-11-10,expense,Food,{i}.00,row {i}\n")
        f.write("11,2026-13-01,expense,Food,5.00,bad date\n")
        f.write("12,2026-11-10,expense,Food,abc,bad amount\n")
    transactions, skipped = core.loadTransactions(TEST_FILE)
    os.remove(TEST_FILE)
    assert skipped == 2
    assert len(transactions) == 10

def testT25NextIdAfterLoad():
    transactions = []
    for i in range(5):
        core.addTransaction(transactions, pastDate, "expense", "Food", "1.00", "x")
    for tx_id in [2, 3, 4]:
        core.deleteTransaction(transactions, tx_id)
    core.saveTransactions(transactions, TEST_FILE)
    loaded, skipped = core.loadTransactions(TEST_FILE)
    os.remove(TEST_FILE)
    assert core.addTransaction(loaded, pastDate, "expense", "Food", "1.00", "new")["id"] == 6

def testT27Performance1000Records():
    transactions = []
    for i in range(1000):
        day = str(date(2024, 1, 1) + timedelta(days=i % 500))
        kind = "income" if i % 2 else "expense"
        category = core.spendingCategories[i % len(core.spendingCategories)]
        core.addTransaction(transactions, day, kind, category, f"{1 + (i % 100) * 0.5:.2f}", f"item {i}")
    start = time.time()
    core.search(transactions, category="Food")
    core.sortTransactions(transactions, "amount", True)

    core.monthlySummary(transactions, "2024-06")
    
    assert time.time() - start < 1.0

def testFindById():

    transactions = []
    t = core.addTransaction(transactions, pastDate, "expense", "Food", "5.00", "x")

    assert core.findTransaction(transactions, 1) == t

    assert core.findTransaction(transactions, "1") == t
    assert fails(core.findTransaction, transactions, 999)


if __name__ == "__main__":
    testFindById()
    print("All test have been passed succesfully.")


def testT26OverBudgetBoundary():
    transactions = []
    budgets = {}
    core.setBudget(budgets, "Food", "100.00")
    core.addTransaction(transactions, "2026-11-05", "expense", "Food", "100.00", "at limit")
    assert core.overBudget(transactions, budgets, "2026-11") == []
    core.addTransaction(transactions, "2026-11-06", "expense", "Food", "20.00", "over")
    assert core.overBudget(transactions, budgets, "2026-11") == [("Food", 20.00)]

def testT28BudgetSaveLoadRoundTrip():
    budgets = {}
    core.setBudget(budgets, "Food", "100.00")
    core.setBudget(budgets, "Transport", "40.00")
    core.saveBudgets(budgets, TEST_FILE)
    loaded = core.loadBudgets(TEST_FILE)
    os.remove(TEST_FILE)
    assert loaded == {"Food": 100.00, "Transport": 40.00}

def testT29SetBudgetInvalid():
    assert fails(core.setBudget, {}, "Pets", "10.00")
    assert fails(core.setBudget, {}, "Food", "-5")

def testSearchByKindOnly():

    transactions = makeSearchData()

    core.addTransaction(transactions, "2026-11-01", "income", "Salary", "1800.00", "November pay")
    income = core.search(transactions, kind="income")
    assert len(income) == 1

    assert income[0]["kind"] == "income"

    expenses = core.search(transactions, kind="expense")
    assert len(expenses) == 3

    for t in expenses:

        assert t["kind"] == "expense"


def test_sort_by_category_alphabetical():
    transactions = []
    core.addTransaction(transactions, "2026-11-10", "expense", "Transport", "3.00", "bus")
    core.addTransaction(transactions, "2026-11-02", "expense", "Food", "10.00", "lunch")
    core.addTransaction(transactions, "2026-11-20", "expense", "Bills", "60.00", "electric")
    categories = [t["category"] for t in core.sortTransactions(transactions, "category")]
    assert categories == ["Bills", "Food", "Transport"]

def test_sort_by_date_both_directions():
    transactions = []
    core.addTransaction(transactions, "2026-11-10", "expense", "Transport", "3.00", "bus")
    core.addTransaction(transactions, "2026-11-02", "expense", "Food", "10.00", "lunch")
    core.addTransaction(transactions, "2026-11-20", "expense", "Bills", "60.00", "electric")
    oldest_first = [t["date"] for t in core.sortTransactions(transactions, "date")]
    assert oldest_first == ["2026-11-02", "2026-11-10", "2026-11-20"]
    newest_first = [t["date"] for t in core.sortTransactions(transactions, "date", True)]
    assert newest_first == ["2026-11-20", "2026-11-10", "2026-11-02"]
