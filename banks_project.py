# Code for ETL operations on Country-GDP data
from io import StringIO
import requests
from bs4 import BeautifulSoup
import pandas as pd
import pyodbc
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
from datetime import datetime


# ---------------------------------------------------------------------------
# SQL Server connection configuration
# ---------------------------------------------------------------------------
# Fill in your SQL Server details below before running.
DB_SERVER = 'localhost'              # e.g. 'localhost', 'MYPC', 'MYPC\\SQLEXPRESS', 'tcp:myserver.database.windows.net,1433'
DB_DATABASE = 'BankETL'              # target database name
DB_USERNAME = None                   # SQL login user (ignored when USE_TRUSTED_AUTH is True)
DB_PASSWORD = None                   # SQL login password (ignored when USE_TRUSTED_AUTH is True)
USE_TRUSTED_AUTH = True              # True = Windows Integrated Auth, False = SQL login/password
ODBC_DRIVER = 'ODBC Driver 17 for SQL Server'  # or 'ODBC Driver 18 for SQL Server'


def build_engine():
    """Create and return a SQLAlchemy engine connected to SQL Server."""
    if USE_TRUSTED_AUTH:
        conn_str = (
            f"Driver={{{ODBC_DRIVER}}};"
            f"Server={DB_SERVER};"
            f"Database={DB_DATABASE};"
            f"Trusted_Connection=yes;"
        )
    else:
        conn_str = (
            f"Driver={{{ODBC_DRIVER}}};"
            f"Server={DB_SERVER};"
            f"Database={DB_DATABASE};"
            f"UID={DB_USERNAME};"
            f"PWD={DB_PASSWORD};"
        )
    encoded = quote_plus(conn_str)
    return create_engine("mssql+pyodbc:///?odbc_connect=" + encoded)


engine = build_engine()


def log_progress(message):
    """This function logs the mentioned message of a given stage of the
    code execution to a log file. Function returns nothing"""

    with open('./logs/code_log.txt', 'a') as f:
        f.write(f'{datetime.now()}: {message}\n')


def extract(url, table_attribs):
    """ This function aims to extract the required
    information from the website and save it to a data frame. The
    function returns the data frame for further processing. """

    soup = BeautifulSoup(requests.get(url).text, 'html.parser')
    table = soup.find('span', string=table_attribs).find_next('table')
    df = pd.read_html(StringIO(str(table)))[0]

    log_progress('Data extraction complete. Initiating Transformation process')

    return df


def transform(df, csv_path):
    """ This function accesses the CSV file for exchange rate
    information, and adds three columns to the data frame, each
    containing the transformed version of Market Cap column to
    respective currencies"""

    exchange_rate = pd.read_csv(csv_path, index_col=0).to_dict()['Rate']

    df['MC_GBP_Billion'] = round(df['Market cap (US$ billion)'] * exchange_rate['GBP'], 2)
    df['MC_EUR_Billion'] = round(df['Market cap (US$ billion)'] * exchange_rate['EUR'], 2)
    df['MC_INR_Billion'] = round(df['Market cap (US$ billion)'] * exchange_rate['INR'], 2)

    print(df)

    log_progress('Data transformation complete. Initiating Loading process')

    return df


def load_to_csv(df, output_path):
    """ This function saves the final data frame as a CSV file in
    the provided path. Function returns nothing."""

    df.to_csv(output_path)

    log_progress('Data saved to CSV file')


def load_to_db(df, table_name):
    """ This function saves the final data frame to a SQL Server
    table with the provided name. Function returns nothing."""

    df.to_sql(table_name, engine, if_exists='replace', index=False)

    log_progress('Data loaded to Database as a table, Executing queries')


def run_query(query_statement):
    """ This function runs the query on the SQL Server table and
    prints the output on the terminal. Function returns nothing. """

    with engine.connect() as conn:
        result = conn.execute(text(query_statement))
        rows = result.fetchall()

    log_progress('Process Complete')

    return rows


if __name__ == '__main__':
    url = 'https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks'
    output_csv_path = './output/Largest_banks_data.csv'
    table_name = 'Largest_banks'
    #
    log_progress('Preliminaries complete. Initiating ETL process')
    #

    df = extract(url, 'By market capitalization')

    transform(df, './input/exchange_rate.csv')

    load_to_csv(df, output_csv_path)

    load_to_db(df, table_name)

    # ---- Validation: verify row count matches between CSV and SQL Server ----
    csv_df = pd.read_csv(output_csv_path)
    with engine.connect() as conn:
        sql_count = conn.execute(text(f'SELECT COUNT(*) FROM {table_name}')).scalar()
    csv_count = len(csv_df)
    assert sql_count == csv_count, f"Row count mismatch: SQL Server={sql_count}, CSV={csv_count}"
    log_progress(f'Validation passed: {csv_count} rows confirmed in SQL Server and CSV')

    print(run_query('SELECT * FROM Largest_banks'))

    print(run_query('SELECT AVG(MC_GBP_Billion) FROM Largest_banks'))

    print(run_query('SELECT TOP 5 [Bank name] FROM Largest_banks'))
