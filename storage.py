import csv
import os

FILE_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "accounts.csv")  # AI suggestion/help - builds the full path so the csv is found no matter where the app runs from
HEADER = ["ID", "Name", "Type", "Balance"]


def read_accounts()-> list:
    """Function to read the saved accounts, returns a list of rows (empty if there is no file yet)"""
    rows = []
    try:
        with open(FILE_NAME, "r", newline="", encoding="utf-8-sig") as file:  # AI suggestion/help - utf-8-sig so csv files saved by Excel still load
            for row in csv.reader(file):
                if row and row != HEADER:
                    rows.append(row)
    except FileNotFoundError:
        # no file yet on the first run
        pass
    return rows


def write_accounts(rows: list)-> None:
    """Function to save every account row to the csv file"""
    with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(HEADER)
        writer.writerows(rows)
