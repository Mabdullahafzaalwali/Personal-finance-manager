Personal Finance Tracker

> **Note:** I used GitHub Copilot to help review and improve the wording of this README.
A small personal finance tracker for my personal use. it will Record income and expenses, search and sort past transactions, and see monthly totals by category — so i know where my money goes.

It runs entirely offline with Python's standard library only and comes in two versions that share one tested core:

a text / command-line app (cli.py), and
a graphical app (gui.py, Tkinter).
Features
ID	Feature
FR1	it will add a transaction (date, kind, category, amount, description); auto id
FR2	It will view all transactions in a table, newest first
FR3	Search by category, kind and/or month (YYYY-MM)
FR4	Sort by date, amount or category, ascending or descending
FR5	it can edit any field of a transaction, chosen by id
FR6	Delete a transaction by id, after confirmation
FR7	Monthly summary: income, expenses, balance, totals per category
FR8	Saves transactions to a CSV file
FR9	Load transactions at startup it can skip and count bad rows
FR10	Optional per-category monthly budget with an over-budget warning


The Requirements
Python 3.10 or newer.
 Only the standard library (csv, datetime, tkinter, unittest). Tkinter ships with most Python installations.
How to run
From the project folder:

# Text version
python3 cli.py

# Graphical version
python3 gui.py
Both versions load transactions.csv from the project folder at start up (or start empty if it is missing) and save back to it.

Data files
transactions.csv — the data file (six columns: id, date, kind, category, amount, description). The copy in this repository is synthetic sample data; no real personal finances are stored here.
budgets.csv — optional per-category monthly limits (only used by FR10).
Project structure
core.py        Shared logic: Transaction, FinanceTracker, validation, CSV save/load
cli.py         Text front end
gui.py         Tkinter front end
test_core.py   Automated unittest tests for the core
transactions.csv  Sample data (synthetic)

## Features
 Features included in my project.
| ID   | Feature |
|------|---------|
| FR1  | Add a transaction (date, kind, category, amount, description); auto id |
| FR2  | View all transactions in a table, newest first |
| FR3  | Search by category, kind and/or month (YYYY-MM) |
| FR4  | Sort by date, amount or category, ascending or descending |
| FR5  | Edit any field of a transaction, chosen by id |
| FR6  | Delete a transaction by id, after confirmation |
| FR7  | Monthly summary: income, expenses, balance, totals per category |
| FR8  | Save transactions to a CSV file |
| FR9  | Load transactions at start-up; skip and count bad rows |
| FR10 | Optional per-category monthly budget with an over-budget warning |









