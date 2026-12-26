[README.md](https://github.com/user-attachments/files/36865167/README.md)
# Transactions Pipeline

A small Python ETL script that reads transaction data from a CSV file, cleans and validates it, stores it in a SQLite database and prints a summary report.

The sample data in this repository is fictitious.

## What it does

1. **Extract:** reads `transactions.csv`.
2. **Transform:**
   - rejects duplicate IDs
   - rejects missing, non-numeric and negative amounts
   - normalizes merchant names (extra spaces, capitalization)
   - flags transactions above 5,000 for review
3. **Load:** saves the valid rows to a SQLite database (`transactions.db`).
4. **Report:** shows totals per merchant (SQL `GROUP BY`), large transactions and rejected rows with the reason.

## How to run

Requires Python 3. No external libraries.

```bash
python transactions_pipeline.py
```

## Possible improvements

- Handle refunds (negative amounts) separately instead of rejecting them
- Validate the date format
- Add unit tests
