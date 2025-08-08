import argparse
import configparser
from api_client import APIClient
from data_transformer import DataTransformer
from mysql_handler import MySQLHandler
from tabulate import tabulate  # pip install tabulate


# Mapping metric → table
METRIC_TABLE_MAP = {
    "total_cases": "daily_cases",
    "total_deaths": "daily_cases",
    "new_cases": "daily_cases",
    "new_deaths": "daily_cases",
    "total_vaccinations": "daily_vaccinations",
    "new_vaccinations": "daily_vaccinations"
}


def main():
    # Load config
    config = configparser.ConfigParser()
    config.read("config.ini")

    # Initialize components
    api_client = APIClient(config['API']['base_url'], config['API'].get('api_key'))
    db_handler = MySQLHandler(
        config['mysql']['host'],
        config['mysql']['user'],
        config['mysql']['password'],
        config['mysql']['database']
    )
    transformer = DataTransformer()

    # CLI setup
    parser = argparse.ArgumentParser(description="Healthcare ETL CLI")
    subparsers = parser.add_subparsers(dest="command")

    # -------- fetch_data command --------
    fetch_parser = subparsers.add_parser("fetch_data", help="Fetch data and load into MySQL")
    fetch_parser.add_argument("country", help="Country code or name (e.g., USA, IND, India)")
    fetch_parser.add_argument("start_date", help="Start date (YYYY-MM-DD)")
    fetch_parser.add_argument("end_date", help="End date (YYYY-MM-DD)")

    # -------- query_data command --------
    query_parser = subparsers.add_parser("query_data", help="Run predefined queries on MySQL")
    query_subparsers = query_parser.add_subparsers(dest="query_type")

    # total_cases query
    tc_parser = query_subparsers.add_parser("total_cases", help="Get total COVID-19 cases for a country")
    tc_parser.add_argument("country", help="Country code or name")

    # daily_trends query
    dt_parser = query_subparsers.add_parser("daily_trends", help="Get daily metric trends for a country")
    dt_parser.add_argument("country", help="Country code or name")
    dt_parser.add_argument("metric", help="Metric column (e.g., new_cases, new_deaths, total_vaccinations)")

    # top_n_countries_by_metric query
    top_parser = query_subparsers.add_parser("top_n_countries_by_metric", help="Get top N countries by a metric")
    top_parser.add_argument("n", type=int, help="Number of countries to list")
    top_parser.add_argument("metric", help="Metric column (e.g., total_vaccinations, total_cases)")

    # cases_on_date query
    cases_on_date_parser = query_subparsers.add_parser("cases_on_date", help="Get total cases for a country on a date")
    cases_on_date_parser.add_argument("country", help="Country code or name")
    cases_on_date_parser.add_argument("date", help="Date (YYYY-MM-DD)")

    # deaths_on_date query
    deaths_on_date_parser = query_subparsers.add_parser("deaths_on_date", help="Get total deaths for a country on a date")
    deaths_on_date_parser.add_argument("country", help="Country code or name")
    deaths_on_date_parser.add_argument("date", help="Date (YYYY-MM-DD)")

    # top_n_days_by_new_cases query
    top_days_parser = query_subparsers.add_parser("top_n_days_by_new_cases", help="Get top N days with most new cases for a country")
    top_days_parser.add_argument("country", help="Country code or name")
    top_days_parser.add_argument("n", type=int, help="Number of days to return")

    # compare_two_countries query
    compare_parser = query_subparsers.add_parser("compare_two_countries", help="Compare a metric between two countries")
    compare_parser.add_argument("country1", help="First country code or name")
    compare_parser.add_argument("country2", help="Second country code or name")
    compare_parser.add_argument("metric", help="Metric column (e.g., total_cases, total_deaths, total_vaccinations)")

    args = parser.parse_args()

    # -------- Command handling --------
    if args.command == "fetch_data":
        print(f"Fetching data for {args.country} from {args.start_date} to {args.end_date}...")
        raw = api_client.fetch_data(args.country, args.start_date, args.end_date, include_vaccinations=True)
        print(f"Fetched {len(raw)} records.")

        if not raw:
            print("No data found for given parameters.")
            db_handler.close()
            return

        df = transformer.clean_and_transform(raw)
        print(f"Transformed into {len(df)} cleaned records.")

        db_handler.create_tables()
        print("Created/verified database tables.")

        # Split into cases & vaccinations using report_date
        cases_data = df[["country_name", "country_code", "report_date", "total_cases", "new_cases", "total_deaths", "new_deaths"]]
        vax_data = df[["country_name", "country_code", "report_date", "total_vaccinations", "new_vaccinations"]]

        # Insert into separate tables
        db_handler.insert_data("daily_cases", cases_data.to_dict(orient="records"))
        db_handler.insert_data("daily_vaccinations", vax_data.to_dict(orient="records"))

        print(f"Inserted/updated {len(df)} records for cases and vaccinations into database '{config['mysql']['database']}'.")

    elif args.command == "query_data":
        # Determine table for metric if applicable
        if hasattr(args, "metric"):
            metric = args.metric
            table = METRIC_TABLE_MAP.get(metric, "daily_cases")
        else:
            table = "daily_cases"

        # Total cases
        if args.query_type == "total_cases":
            sql = f"""
                SELECT MAX(total_cases) AS total_cases
                FROM daily_cases
                WHERE LOWER(country_name) LIKE LOWER('%{args.country}%')
                   OR LOWER(country_code) LIKE LOWER('%{args.country}%')
            """
            result = db_handler.query_data(sql)
            total = result[0]["total_cases"] if result and result[0]["total_cases"] else 0
            print(f"Total COVID-19 Cases in {args.country}: {total:,}")

        # Daily trends
        elif args.query_type == "daily_trends":
            sql = f"""
                SELECT report_date, {metric}
                FROM {table}
                WHERE LOWER(country_name) LIKE LOWER('%{args.country}%')
                   OR LOWER(country_code) LIKE LOWER('%{args.country}%')
                ORDER BY report_date
            """
            result = db_handler.query_data(sql)
            if result:
                rows = [(r["report_date"], r[metric]) for r in result]
                print(tabulate(rows, headers=["Date", metric.replace('_', ' ').title()], tablefmt="grid"))
            else:
                print("No data found.")

        # Top N countries by metric
        elif args.query_type == "top_n_countries_by_metric":
            sql = f"""
                SELECT country_name, MAX({metric}) as total
                FROM {table}
                GROUP BY country_name
                ORDER BY total DESC
                LIMIT {args.n}
            """
            result = db_handler.query_data(sql)
            if result:
                ranked = [(i + 1, r["country_name"], r["total"]) for i, r in enumerate(result)]
                print(tabulate(ranked, headers=["Rank", "Country", metric.replace('_', ' ').title()], tablefmt="grid"))
            else:
                print("No data found.")

        # Cases on a specific date
        elif args.query_type == "cases_on_date":
            sql = f"""
                SELECT total_cases
                FROM daily_cases
                WHERE (LOWER(country_name) LIKE LOWER('%{args.country}%')
                       OR LOWER(country_code) LIKE LOWER('%{args.country}%'))
                  AND report_date = '{args.date}'
            """
            result = db_handler.query_data(sql)
            if result and result[0]["total_cases"] is not None:
                print(f"Total COVID-19 cases in {args.country} on {args.date}: {result[0]['total_cases']:,}")
            else:
                print("No data found for given parameters.")

        # Deaths on a specific date
        elif args.query_type == "deaths_on_date":
            sql = f"""
                SELECT total_deaths
                FROM daily_cases
                WHERE (LOWER(country_name) LIKE LOWER('%{args.country}%')
                       OR LOWER(country_code) LIKE LOWER('%{args.country}%'))
                  AND report_date = '{args.date}'
            """
            result = db_handler.query_data(sql)
            if result and result[0]["total_deaths"] is not None:
                print(f"Total COVID-19 deaths in {args.country} on {args.date}: {result[0]['total_deaths']:,}")
            else:
                print("No data found for given parameters.")

        # Top N days by new cases
        elif args.query_type == "top_n_days_by_new_cases":
            sql = f"""
                SELECT report_date, new_cases
                FROM daily_cases
                WHERE (LOWER(country_name) LIKE LOWER('%{args.country}%')
                       OR LOWER(country_code) LIKE LOWER('%{args.country}%'))
                ORDER BY new_cases DESC
                LIMIT {args.n}
            """
            result = db_handler.query_data(sql)
            if result:
                rows = [(r["report_date"], r["new_cases"]) for r in result]
                print(tabulate(rows, headers=["Date", "New Cases"], tablefmt="grid"))
            else:
                print("No data found.")

        # Compare two countries
        elif args.query_type == "compare_two_countries":
            sql = f"""
                # SELECT country_name, MAX({metric}) as total
                FROM {table}
                WHERE LOWER(country_name) LIKE LOWER('%{args.country1}%')
                   OR LOWER(country_code) LIKE LOWER('%{args.country1}%')
                   OR LOWER(country_name) LIKE LOWER('%{args.country2}%')
                   OR LOWER(country_code) LIKE LOWER('%{args.country2}%')
                GROUP BY country_name
            """
            result = db_handler.query_data(sql)
            if result:
                rows = [(r["country_name"], r["total"]) for r in result]
                print(tabulate(rows, headers=["Country", metric.replace('_', ' ').title()], tablefmt="grid"))
            else:
                print("No data found.")

        else:
            print("Please provide a valid query type. Run with --help for options.")

    else:
        parser.print_help()

    # Close DB connection
    db_handler.close()


if __name__ == "__main__":
    main()
