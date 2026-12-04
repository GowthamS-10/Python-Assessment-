# Python-Assessment-

## Task 1

Run the employee salary assessment from the repository root:

```powershell
python Assessment\Task1.py
```

The script reads `employees.csv` in the repository root. The included CSV is
synthetic sample data.

## Task 2

Install the required packages and run the CSV, JSON, Excel, and optional PDF
processing task:

```powershell
python -m pip install -r requirements.txt
python Assessment\Task2.py
```

Generated files are written to `Assessment`.

Task 2 reads the included synthetic five-row CSV at
`Assessment\employees.csv`.

## Task 3

Task 3 fetches demo users from JSONPlaceholder and verifies HMAC signatures
locally. It requires internet access and the `API_KEY` and `WEBHOOK_SECRET`
environment variables. A local `.env` can provide them; Git ignores `.env`
files, and none are committed.

```powershell
python Assessment\Task3.py
```
