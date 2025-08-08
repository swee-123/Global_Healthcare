import mysql.connector
from mysql.connector import pooling
import logging


class MySQLHandler:
    def __init__(self, host, user, password, database, use_pooling=True):
        self.use_pooling = use_pooling

        if self.use_pooling:
            # Connection pooling for performance (good for CLI calls)
            self.pool = pooling.MySQLConnectionPool(
                pool_name="mypool",
                pool_size=5,
                host=host,
                user=user,
                password=password,
                database=database
            )
        else:
            # Single persistent connection
            self.conn = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )

    def get_connection(self):
        """Return a connection object (either from pool or persistent)."""
        if self.use_pooling:
            return self.pool.get_connection()
        return self.conn

    def create_tables(self, sql_file_path="sql/create_tables.sql"):
        """Create required tables for cases and vaccinations."""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            with open(sql_file_path, "r") as f:
                sql_script = f.read()

            for statement in sql_script.strip().split(";"):
                if statement.strip():
                    cursor.execute(statement)
            conn.commit()
            logging.info("Tables created successfully.")
        except mysql.connector.Error as e:
            logging.error(f"MySQL create_tables error: {e}")
            conn.rollback()
        finally:
            cursor.close()
            if self.use_pooling:
                conn.close()

    def insert_data(self, table_name, data_list, pk_fields=('report_date', 'country_name')):
        """Insert or update rows in the given table using UPSERT."""
        if not data_list:
            logging.warning(f"No data provided for table {table_name}.")
            return

        conn = self.get_connection()
        cursor = conn.cursor()

        keys = list(data_list[0].keys())

        # UPSERT query
        insert_query = f"""
            INSERT INTO {table_name} ({', '.join(keys)})
            VALUES ({', '.join(['%s'] * len(keys))})
            ON DUPLICATE KEY UPDATE
            {', '.join([f"{k}=VALUES({k})" for k in keys if k not in pk_fields])}
        """

        records = [tuple(d[k] for k in keys) for d in data_list]

        try:
            cursor.executemany(insert_query, records)
            conn.commit()
            logging.info(f"Inserted/Updated {cursor.rowcount} rows in {table_name}.")
        except mysql.connector.Error as e:
            logging.error(f"MySQL insert error in table {table_name}: {e}")
            conn.rollback()
        finally:
            cursor.close()
            if self.use_pooling:
                conn.close()

    def insert_cases(self, data_list):
        """Insert into daily_cases table."""
        self.insert_data("daily_cases", data_list)

    def insert_vaccinations(self, data_list):
        """Insert into daily_vaccinations table."""
        self.insert_data("daily_vaccinations", data_list)

    def query_data(self, sql_query):
        """Run SELECT queries and return results."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)  # Return rows as dicts
        try:
            cursor.execute(sql_query)
            return cursor.fetchall()
        except mysql.connector.Error as e:
            logging.error(f"MySQL query error: {e}")
            return []
        finally:
            cursor.close()
            if self.use_pooling:
                conn.close()

    def close(self):
        """Close connection if not using pooling."""
        if not self.use_pooling and self.conn:
            self.conn.close()
