import csv                                 
from datetime import date, datetime   

#this is the category of my project.

CATEGORIES = ("Food", "Rent", "Transport", "Bills", "Shopping",
              "Entertainment", "Salary", "Gift", "Other")
KINDS = ("income", "expense")
MAX_AMOUNT = 1000000
MAX_DESCRIPTION_LENGTH = 50          
EARLIEST_DATE = date(2000, 1, 1)            
DATE_FORMAT = "%Y-%m-%d"             
MONTH_FORMAT = "%Y-%m"
DATA_FILE = "transactions.csv"
CSV_HEADER = ("id", "date", "kind", "category", "amount", "description")
BUDGET_FILE = "budgets.csv"
BUDGET_HEADER = ("category", "limit")



