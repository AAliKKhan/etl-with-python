## ETL with Python

##### Project for Cloud Data Engineering Roadmap

### Project 01 : Acquiring and processing information on world's largest banks

- Task 1: Logging function
- Task 2 : Extraction of data
- Task 3 : Transformation of data
- Task 4: Loading to CSV
- Task 5: Loading to Database (**SQL Server**)
- Task 6: Function to Run queries on Database
- Task 7: Verify log entries

## Archiecture

![architecture](./archiecture.jpeg)

## Database Configuration

This project uses **SQL Server** (not SQLite3). Before running, configure the connection in `banks_project.py` / `banks_project.ipynb` / `etl.ipynb`:

```python
DB_SERVER = 'localhost'          # e.g. 'localhost', 'MYPC\SQLEXPRESS', 'tcp:host,1433'
DB_DATABASE = 'BankETL'
DB_USERNAME = None               # set only when USE_TRUSTED_AUTH = False
DB_PASSWORD = None
USE_TRUSTED_AUTH = True          # Windows Integrated Auth
ODBC_DRIVER = 'ODBC Driver 17 for SQL Server'
```

Required packages:

```
pip install pyodbc sqlalchemy pandas lxml requests beautifulsoup4 icecream
```

## Running

```bash
python banks_project.py
```

Outputs:
- `output/Largest_banks_data.csv` — transformed bank data
- `logs/code_log.txt` — ETL stage logs
- `BankETL.dbo.Largest_banks` — SQL Server table with loaded data
