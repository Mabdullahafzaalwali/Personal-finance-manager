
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


    def test_T08_view_empty():
     assert core.newest_first([]) == []

def make_search_data():
    transactions = []
    core.add_transaction(transactions, "2026-11-05", "expense", "Food", "10.00", "nov food")
    core.add_transaction(transactions, "2026-10-05", "expense", "Food", "20.00", "oct food")
    core.add_transaction(transactions, "2026-11-06", "expense", "Transport", "3.00", "nov bus")
    return transactions

def test_T09_search_category_and_month():
    results = core.search(make_search_data(), category="Food", month="2026-11")
    assert len(results) == 1
    assert results[0]["category"] == "Food"
    assert results[0]["date"].startswith("2026-11")

def test_T10_search_boundaries():
    transactions = make_search_data()
    assert core.search(transactions) == core.newest_first(transactions)
    assert core.search(transactions, category="Rent") == []

def test_T11_search_invalid_month():
    assert fails(core.search, make_search_data(), "", "", "Nov 2026")

def test_T12_sort_amount_descending():
    transactions = []
    for amount in ["5.00", "20.00", "1.50"]:
        core.add_transaction(transactions, pastDate, "expense", "Food", amount, "x")
    amounts = [t["amount"] for t in core.sort_transactions(transactions, "amount", True)]
    assert amounts == [20.00, 5.00, 1.50]

def test_T13_sort_boundaries():
    assert core.sort_transactions([], "amount") == []
    transactions = []
    core.add_transaction(transactions, pastDate, "expense", "Food", "5.00", "one")
    assert len(core.sort_transactions(transactions, "amount")) == 1
    core.add_transaction(transactions, pastDate, "expense", "Food", "5.00", "two")
    assert len(core.sort_transactions(transactions, "amount")) == 2

def test_T14_sort_invalid_field():
    assert fails(core.sort_transactions, [], "colour")

