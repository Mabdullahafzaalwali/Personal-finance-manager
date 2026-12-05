import csv
from datetime import date, datetime

# Categories i can put a transaction under.
spendingCategories = ("Food", "Rent", "Transport", "Bills", "Shopping",
                      "Entertainment", "Salary", "Gift", "Other")


moneyDirections = ("income", "expense")

biggestAllowedAmount = 1000000
longestNoteLength = 50
firstAllowedDate = date(2000, 1, 1)



fullDatePattern = "%Y-%m-%d"
yearMonthPattern = "%Y-%m"


transactionsFile = "transactions.csv"
transactionColumns = ("id", "date", "kind", "category", "amount", "description")


budgetsFile = "budgets.csv"
budgetColumns = ("category", "limit")




