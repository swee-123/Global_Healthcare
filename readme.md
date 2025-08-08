# Global Healthcare Data ETL & Analysis CLI

A Python-based **ETL (Extract, Transform, Load)** and **analysis** tool that fetches public healthcare data, processes it, stores it in a MySQL database, and provides a **command-line interface** for querying and reporting.

## Features

- Extract data from public healthcare APIs or mock JSON datasets.
- Transform raw data into a clean, structured format.
- Load processed data into MySQL.
- CLI-based query system to analyze and compare healthcare data.
- Supports multiple countries (10+).
- Expanded query types for flexible analysis.

## Project Structure
project-root/
│
├── main.py # CLI entry point
├── extract.py # Data extraction logic
├── transform.py # Data cleaning & transformation
├── load.py # Load data into MySQL
├── config.py # MySQL configuration
├── queries.py # Query handling functions
├── requirements.txt # Python dependencies
└── README.md # Project documentation
2. Clone the repository
```bash
git clone https://github.com/your-username/global-healthcare-etl-cli.git
cd global-healthcare-etl-cli
2. Set up a virtual environment

bash
Copy
Edit
python -m venv venv
# Activate:
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
Install dependencies

bash
Copy
Edit
pip install -r requirements.txt
Configure MySQL connection
Edit config.py with your database credentials:

python
Copy
Edit
MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = "yourpassword"
MYSQL_DATABASE = "healthcare_db"
Create the database:

sql
Copy
Edit
CREATE DATABASE healthcare_db;
Usage
Run ETL process
bash
Copy
Edit
python main.py --etl
Extracts, transforms, and loads data into MySQL.

Run CLI queries
bash
Copy
Edit
python main.py --query
Sample options:

View all countries

Get stats for a specific country

Compare multiple countries

Filter data by year or parameter

Sample Output
markdown
Copy
Edit
Country     | Year | Life Expectancy | Health Spending (% GDP)
---------------------------------------------------------------
India       | 2023 | 70.2             | 3.1
USA         | 2023 | 78.5             | 17.7
Technologies Used
Python 3.x

MySQL

Pandas

Requests

mysql-connector-python

Author
Swetha T
