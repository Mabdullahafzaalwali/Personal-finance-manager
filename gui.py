
import os
from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

import core

if os.path.exists(core.DATA_FILE):
    transactions, skipped = core.load_transactions()
    start_message = f"Loaded {len(transactions)} records, skipped {skipped} bad row(s)."
else:
    transactions = []
    start_message = "No saved data found, starting a new file."
budgets = core.load_budgets()

editing_id = None  # None means the form is adding, not editing
shown = []
sort_field = ""
sort_descending = False