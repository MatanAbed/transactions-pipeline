import csv
import sqlite3

LARGE_AMOUNT = 5000  # מעל הסכום הזה העסקה מסומנת לבדיקה


def read_rows(path):
    """קריאת קובץ CSV. כל שורה הופכת למילון."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clean_rows(rows):
    """מסנן כפילויות וסכומים לא תקינים, ומאחד את שמות בתי העסק."""
    clean, rejected, seen_ids = [], [], set()

    for row in rows:
        if row["id"] in seen_ids:
            rejected.append((row["id"], "duplicate"))
            continue
        seen_ids.add(row["id"])

        try:
            amount = float(row["amount"])
        except ValueError:
            rejected.append((row["id"], "invalid amount"))
            continue

        if amount < 0:
            rejected.append((row["id"], "negative amount"))
            continue

        merchant = row["merchant"].strip().title()
        is_large = int(amount > LARGE_AMOUNT)
        clean.append((int(row["id"]), row["date"], merchant, amount, is_large))

    return clean, rejected


def save_to_db(rows, db_path):
    """שמירה למסד נתונים SQLite."""
    conn = sqlite3.connect(db_path)
    conn.execute("DROP TABLE IF EXISTS transactions")
    conn.execute(
        "CREATE TABLE transactions "
        "(id INTEGER PRIMARY KEY, date TEXT, merchant TEXT, amount REAL, is_large INTEGER)"
    )
    conn.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?, ?)", rows)
    conn.commit()
    return conn


def print_report(conn, rejected):
    """סיכום: סכום לכל בית עסק, עסקאות חריגות ושורות שנדחו."""
    print("Total per merchant:")
    query = """SELECT merchant, COUNT(*), SUM(amount)
               FROM transactions
               GROUP BY merchant
               ORDER BY SUM(amount) DESC"""
    for merchant, count, total in conn.execute(query):
        print(f"  {merchant}: {count} transactions, {total:.2f}")

    print("Large transactions:")
    query = "SELECT id, merchant, amount FROM transactions WHERE is_large = 1"
    for row in conn.execute(query):
        print(" ", row)

    print("Rejected rows:")
    for row in rejected:
        print(" ", row)


if __name__ == "__main__":
    rows = read_rows("transactions.csv")
    clean, rejected = clean_rows(rows)
    conn = save_to_db(clean, "transactions.db")
    print_report(conn, rejected)
    conn.close()
