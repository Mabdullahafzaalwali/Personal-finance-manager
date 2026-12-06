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

def validateDate(dateText): 
                                    
    """Return dateText as a date between firstAllowedDate and today."""
    text = str(dateText).strip()                                  
    parts = text.split("-")

    if (len(parts) != 3 or len(parts[0]) != 4 or len(parts[1]) != 2
            or len(parts[2]) != 2 or not all(part.isdigit() for part in parts)):
        raise ValueError("Date must be in the format YYYY-MM-DD.")
    try:
        value = datetime.strptime(text, fullDatePattern).date()  
    except ValueError:
        raise ValueError("That date does not exist.")
    if value < firstAllowedDate or value > date.today():         
        raise ValueError(f"Date must be between {firstAllowedDate} and today.") 
    return value

def validateKind(kindText):                               
    """Return the kind in lower case, or raise ValueError."""
    text = str(kindText).strip().lower()                   
    if text not in moneyDirections:                     
        raise ValueError("Kind must be income or expense.")
    return text




