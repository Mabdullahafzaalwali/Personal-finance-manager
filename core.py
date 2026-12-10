import csv
from datetime import date, datetime

# Categories i can put a transaction under.
spendingCategories = ("Food", "Rent", "Transport", "Bills", "Shopping",
                      "Entertainment", "Salary", "Gift", "Other")

BudgetsFile = "budgets.csv"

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
                              #len func return the no of items in an obj as an integer      
    """Return dateText as a date between firstAllowedDate and today."""
    text = str(dateText).strip()                                  
    parts = text.split("-")

    if (len(parts) != 3 or len(parts[0]) != 4 or len(parts[1]) != 2 #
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

def transactionToRow(t):

       return [str(t["id"]), t["date"], t["kind"], t["category"], f"{t['amount']:.2f}", t["description"]]

def rowToTransaction(row):

    if len(row) != 6:

          
          raise ValueError("the  row must have exactly six  columns.")
    if not row[0].isdigit():
            raise ValueError("the ID must always be a whole number.")
    return {
         "id": int(row[0]),
          "date": str(validateDate(row[1])),
          "kind": validateKind(row[2]),
           "category": validateCategory(row[3]),
           "amount": validateAmount(row[4]),
           "description": validateDescription(row[5]),




    }
def addTransaction(transactions, dateText, kind, category, amount, description=""):


    newId = 1
    for t in transactions:

        if t["id"] >= newId:

            newId = t["id"] + 1

    transaction = {
         "id": newId,
         "date": str(validateDate(dateText)),

          "kind": validateKind(kind),

          "category": validateCategory(category),

          "amount": validateAmount(amount),

          "description": validateDescription(description),
    }
    transactions.append(transaction)
    return transaction

def findTransaction(transactions, txId):
    for t in transactions:
        if str(t["id"]) == str(txId).strip():
            return t
    raise ValueError(f"there will be no transction with ID {txId}.")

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
        if month and not str(t["date"]).startswith(month):

            continue
        results.append(t)
    return results

def byAmount(t):
       return  t["amount"]

def byCategory(t): 
      
      return t["category"]

def sortTransactions(transactions, by, descending=False):



    if by == "date":
        return sorted(transactions, key=byDate, reverse=descending)
    
    if by == "amount":
        return sorted(transactions, key=byAmount, reverse=descending)


    
    if by == "category":
        return sorted(transactions, key=byCategory, reverse=descending)
    raise ValueError("Sort field must bedate, amount or category.")


def editTransaction(transactions, txId, dateText, kind, category, amount, description):
    t = findTransaction(transactions, txId)
    
    newDate = validateDate(dateText)


    newKind = validateKind(kind)

    newCategory = validateCategory(category)
    
    newAmount = validateAmount(amount)

    newDescription = validateDescription(description)
    t["date"] = str(newDate)

    t["kind"] = newKind

    t["category"] = newCategory

    #edit and delete feature

    t["amount"] = newAmount
    t["description"] = newDescription

    return t

def deleteTransaction(transactions, txId):
    t = findTransaction(transactions, txId)
    transactions.remove(t)
    return t 

def monthlySummary(transactions, month):
    month = validateMonth(month)
    income = 0
    expenses = 0
    byCategory = {}
    for t in transactions:
        if not str(t["date"]).startswith(month):
            continue
        if t["kind"] == "income":
            income += t["amount"]
        else:
            expenses += t["amount"]
            if t["category"] in byCategory:
                byCategory[t["category"]] += t["amount"]
            else:
                byCategory[t["category"]] = t["amount"]
    for category in byCategory:
        byCategory[category] = round(byCategory[category], 2)
    return {
        "income": round(income, 2),
        "expenses": round(expenses, 2),
        "balance": round(income - expenses, 2),
        "byCategory": byCategory,
    }
def saveTransactions(transactions, path = transactionsFile):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(transactionColumns)
        for t in transactions:
            writer.writerow(transactionToRow(t))

def loadTransactions(path= transactionsFile):
    
    transactions = []
    skipped = 0
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
    except FileNotFoundError:
        return transactions, skipped
    for row in rows:
        if list(row) == list(transactionColumns) or row == []:
            continue
        try:
            transactions.append(rowToTransaction(row))
        except ValueError:
            skipped += 1
    return transactions, skipped

def setBudget(budgets, category, limit):
    category = validateCategory(category)
    limit = validateAmount(limit)
    budgets[category] = limit
    return budgets

def overBudget(transactions, budgets, month):
    month = validateMonth(month)
    spent = {}
    for t in transactions:
        if t["kind"] != "expense":
            continue
        if not str(t["date"]).startswith(month):
            continue
        if t["category"] in spent:
            spent[t["category"]] += t["amount"]
        else:
            spent[t["category"]] = t["amount"]
    results = []
    for category in budgets:
        used = spent.get(category, 0)
        if used > budgets[category]:
            results.append((category, round(used - budgets[category], 2)))
    return results

def saveBudgets(budgets, path=budgetsFile):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(budgetColumns)
        for category in budgets:
            writer.writerow([category, f"{budgets[category]:.2f}"])

def loadBudgets(path=budgetsFile):
    budgets = {}
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
    except FileNotFoundError:
        return budgets
    for row in rows:
        if list(row) == list(budgetColumns) or row == []:
            continue
        try:
            category = validateCategory(row[0])
            limit = validateAmount(row[1])
        except ValueError:
            continue
        budgets[category] = limit
    return budgets

def set_budget(budgets, category, limit):
    budgets[validateCategory(category)] = validateAmount(limit)

def over_budget(transactions, budgets, month):
    spent = monthlySummary(transactions, month)["byCategory"]
    results = []
    for category in budgets:
        over = round(spent.get(category, 0) - budgets[category], 2)
        # Spending exactly the limit is fine, so only a positive amount counts.
        if over > 0:
            results.append((category, over))
    return results

def save_budgets(budgets, path=budgetsFile):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["category", "limit"])
        for category in budgets:
            writer.writerow([category, f"{budgets[category]:.2f}"])

def load_budgets(path=budgetsFile):
    budgets = {}
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
    except FileNotFoundError:
        return budgets
    for row in rows:
        if row == ["category", "limit"] or len(row) != 2:
            continue
        try:
            set_budget(budgets, row[0], row[1])
        except ValueError:
            pass
    return budgets




