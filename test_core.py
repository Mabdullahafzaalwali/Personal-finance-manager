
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

    t = core.add_transaction(transactions, pastDate, "expense", "Food", "12.50", "Lunch")

    assert t["id"] == 1
    assert len(transactions) == 1
    assert t["amount"] == 12.50

def testT02AddBoundaryAmounts():
    transactions = []
    core.add_transaction(transactions, pastDate, "expense", "Food", "0.01", "min")

    core.add_transaction(transactions, pastDate, "income", "Salary", "1000000.00", "max")
    assert len(transactions) == 2

def testT03AddBoundaryDates():
    transactions = []
    core.add_transaction(transactions, "2000-01-01", "expense", "Food", "5.00", "earliest")

    core.add_transaction(transactions, TODAY, "expense", "Food", "5.00", "today")
    assert len(transactions) == 2

def testT04AddInvalidAmounts():
    transactions = []
    for bad in ["abc", "0", "-5", "10.999"]:

        assert fails(core.add_transaction, transactions, pastDate, "expense", "Food", bad, "x")
    assert len(transactions) == 0

def testT05AddInvalidDates():
    for bad in ["24/11/2026", "2026-02-30", TOMORROW]:

        assert fails(core.add_transaction, [], bad, "expens", "Food", "5.00", "x")

def testT06AddInvalidCategoryAndDescription():
    assert fails(core.add_transaction, [], pastDate, "expense", "Pets", "5.00", "x")

    assert fails(core.add_transaction, [], pastDate, "expense", "Food", "5.00", "x" * 51)

def testT07ViewNewestFirst():
    transactions = []
    core.add_transaction(transactions, "2026-11-01", "expense", "Food", "1.00", "a")

    core.add_transaction(transactions, "2026-11-20", "expense", "Food", "2.00", "b")

    core.add_transaction(transactions, "2026-11-10", "expense", "Food", "3.00", "c")
    dates = [t["date"] for t in core.newest_first(transactions)]
    assert dates == ["2026-11-20", "2026-11-10", "2026-11-01"]


    def testT08ViewEmpty():
     assert core.newest_first([]) == []

def makeSearchData():
    transactions = []
    core.add_transaction(transactions, "2026-11-05", "expense", "Food", "10.00", "nov food")
    core.add_transaction(transactions, "2026-10-05", "expense", "Food", "20.00", "oct food")
    core.add_transaction(transactions, "2026-11-06", "expense", "Transport", "3.00", "nov bus")
    return transactions

def testT09SearchCategoryAndMonth():
    results = core.search(makeSearchData(), category="Food", month="2026-11")
    assert len(results) == 1
    assert results[0]["category"] == "Food"
    assert results[0]["date"].startswith("2026-11")

def testT10SearchBoundaries():
    transactions = makeSearchData()
    assert core.search(transactions) == core.newest_first(transactions)
    assert core.search(transactions, category="Rent") == []

def testT11SearchInvalidMonth():
    assert fails(core.search, makeSearchData(), "", "", "Nov 2026")

def testT12SortAmountDescending():
    transactions = []
    for amount in ["5.00", "20.00", "1.50"]:
        core.add_transaction(transactions, pastDate, "expense", "Food", amount, "x")
    amounts = [t["amount"] for t in core.sort_transactions(transactions, "amount", True)]
    assert amounts == [20.00, 5.00, 1.50]

def testT13SortBoundaries():
    assert core.sort_transactions([], "amount") == []
    transactions = []
    core.add_transaction(transactions, pastDate, "expense", "Food", "5.00", "one")
    assert len(core.sort_transactions(transactions, "amount")) == 1

    core.add_transaction(transactions, pastDate, "expense", "Food", "5.00", "two")

    assert len(core.sort_transactions(transactions, "amount")) == 2


def testT14SortInvalidField():
    assert fails(core.sort_transactions, [], "colour")

def testT15EditNormal():
    transactions = []
    core.add_transaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    core.add_transaction(transactions, pastDate, "expense", "Transport", "3.00", "b")

    core.edit_transaction(transactions, 1, pastDate, "expense", "Food", "20.00", "a")

    assert core.find_transaction(transactions, 1)["amount"] == 20.00

    assert core.find_transaction(transactions, 2)["amount"] == 3.00

def testT16EditInvalid():
    transactions = []
    core.add_transaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    assert fails(core.edit_transaction, transactions, 999, pastDate, "expense", "Food", "5.00", "a")

    assert fails(core.edit_transaction, transactions, 1, pastDate, "expense", "Pets", "-1", "a")

    assert core.find_transaction(transactions, 1)["amount"] == 10.00

    assert core.find_transaction(transactions, 1)["category"] == "Food"

def testT17DeleteNormal():
    transactions = []
    core.add_transaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    core.add_transaction(transactions, pastDate, "expense", "Transport", "3.00", "b")

    core.delete_transaction(transactions, 2)

    assert len(transactions) == 1

    assert fails(core.find_transaction, transactions, 2)

def testT18DeleteInvalid():   #invalid test case for delete transaction.
    transactions = []
    core.add_transaction(transactions, pastDate, "expense", "Food", "10.00", "a")

    assert fails(core.delete_transaction, transactions, 999)

    assert len(transactions) == 1

def testT19SummaryNormal():   
    transactions = []
    core.add_transaction(transactions, pastDate, "income", "Salary", "1000.00", "pay")

    core.add_transaction(transactions, pastDate, "expense", "Food", "250.00", "food")

    core.add_transaction(transactions, pastDate, "expense", "Transport", "50.00", "bus")

    result = core.monthly_summary(transactions, pastDate)
    assert result["income"] == 1000.00

    assert result["expenses"] == 300.00
    assert result["balance"] == 700.00
    assert result["by_category"] == {"Food": 250.00, "Transport": 50.00}

def testT20SummaryEmptyMonth(): #summary for a month with no transactions..
    result = core.monthly_summary([], "2020-01")
    assert result == {"income": 0, "expenses": 0, "balance": 0, "by_category": {}}

def testT21SummaryMonthBoundary():
    transactions = []
    core.add_transaction(transactions, "2026-10-31", "expense", "Food", "10.00", "in month")

    core.add_transaction(transactions, "2026-11-01", "expense", "Food", "99.00", "next month")

    result = core.monthly_summary(transactions, "2026-10")
    assert result["expenses"] == 10.00
    assert result["by_category"] == {"Food": 10.00}