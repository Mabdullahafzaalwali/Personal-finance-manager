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


def validateCategory(categoryText):                                   
    """Return the category spelled the way spendingCategories spells it, or raise ValueError."""
    text = str(categoryText).strip()                                 
    for category in spendingCategories:                                
        if category.lower() == text.lower():
            return category
    raise ValueError("Category must be one of: " + ", ".join(spendingCategories) + ".")  





def validateAmount(amountText):                                     
    """Return amountText as a number above 0, up to biggestAllowedAmount, with at most 2 decimal places."""
    text = str(amountText).strip()                                   
    try:
        value = float(text)
    except ValueError:
        raise ValueError("Warning!! only numbers are allowed, for example 11.50.")
    
    if value != value: 
        raise ValueError("Warning!! only numbers are allowed, for example 11.50.")
    
    if value <= 0:
        raise ValueError("Amount must be > than 0.")
    
    if value > biggestAllowedAmount:                                  
        raise ValueError(f"Amount must be at most {biggestAllowedAmount:,.2f}.")  
    
    if "." in text and len(text.split(".")[1]) > 2:
        raise ValueError("Amount can have only 2 decimal places.")
    return round(value, 2)


def validateDescription(text):
    text = str(text).strip()
    if len(text) > longestNoteLength:

        raise ValueError("Description can be at most 50 characters.")
    return text

def validateMonth(text):
    text = str(text).strip()
    parts = text.split("-")
    
    if len(parts) != 2 or len(parts[0]) != 4 or len(parts[1]) != 2:
        raise ValueError("Month must be in the format YYYY-MM.")
    if not (parts[0].isdigit() and parts[1].isdigit()):
        raise ValueError("Month must be in the format YYYY-MM.")
    if int(parts[1]) < 1 or int(parts[1]) > 12:
        raise ValueError("Month must be in the format YYYY-MM.")
    return text

def transaction_to_row(t):

       return [str(t["id"]), t["date"], t["kind"], t["category"], f"{t['amount']:.2f}", t["description"]]

def row_to_transaction(row):

    if len(row) != 6:

          
          raise ValueError("the  row must have exactly six  columns.")
    if not row[0].isdigit():
            raise ValueError("the ID must always be a whole number.")
    return {
         "id": int(row[0]),
          "date": validateDate(row[1]),
          "kind": validateKind(row[2]),
           "category": validateCategory(row[3]),
           "amount": validateAmount(row[4]),
           "description": validateDescription(row[5]),




    }
def addTransaction(transactions, dateText, kind, category, amount, description=""):


    new_id = 1
    for t in transactions:

        if t["id"] >= new_id:

            new_id = t["id"] + 1

    transaction = {
         "id": new_id,
         "date": validateDate(dateText),

          "kind": validateKind(kind),

          "category": validateCategory(category),

          "amount": validateAmount(amount),

          "description": validateDescription(description),
    }
    transactions.append(transaction)
    return transaction

def findTransaction(transactions, tx_id):
    for t in transactions:
        if str(t["id"]) == str(tx_id).strip():
            return t
    raise ValueError(f"there will be no transction with ID {tx_id}.")

def byDate(t):
    return (t["date"], t["id"])

def newestFirst(transactions):
    return sorted(transactions, key=byDate, reverse=True)


def search(transactions, category="", kind="", month=""):

    if category:
        category = validateCategory(category)

    if kind:
        kind = validateKind(kind)

    if month:
        month = validateMonth(month)

    results = []
    for t in newestFirst(transactions):

        if category and t["category"] != category:
            continue
        if kind and t["kind"] != kind:

            continue
        if month and not t["date"].startswith(month):

            continue
        results.append(t)
    return results

def by_amount(t):
       return  t["amount"]

def by_category(t): 
      
      return t["category"]

def sort_transactions(transactions, by, descending=False):



    if by == "date":
        return sorted(transactions, key=byDate, reverse=descending)
    
    if by == "amount":
        return sorted(transactions, key=by_amount, reverse=descending)


    
    if by == "category":
        return sorted(transactions, key=by_category, reverse=descending)
    raise ValueError("Sort field must bedate, amount or category.")