import json
import logging
from datetime import datetime


class APIClient:
    # Map common ISO codes / variations to JSON keys
    COUNTRY_MAP = {
        "USA": "United States",
        "US": "United States",
        "IND": "India",
        "GBR": "United Kingdom",
        "UK": "United Kingdom"
        # Add more mappings as needed
    }

    def __init__(self, json_path, api_key=None):
        self.json_path = json_path
        self.api_key = api_key

    def fetch_data(self, country, start_date, end_date, include_vaccinations=True):
        """
        Fetches case/death data and optionally vaccination data for a given country and date range.
        Dates must be in YYYY-MM-DD format.
        """
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Normalize the input country
            search_key = self.COUNTRY_MAP.get(country.upper(), country.title())

            # Try case-insensitive match if mapping not found
            if search_key not in data:
                for key in data.keys():
                    if key.strip().lower() == country.strip().lower():
                        search_key = key
                        break
                else:
                    logging.error(f"Country '{country}' not found in JSON data.")
                    return []

            records = data[search_key]
            results = []

            for record in records:
                date_str = record.get("date")
                if not date_str:
                    continue

                try:
                    datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    continue

                if start_date <= date_str <= end_date:
                    result_entry = {
                        "date": date_str,
                        "country_name": search_key,         # human-readable name
                        "country_code": country.upper(),    # ISO/code user passed
                        "total_cases": record.get("total_cases", 0),
                        "new_cases": record.get("new_cases", 0),
                        "total_deaths": record.get("total_deaths", 0),
                        "new_deaths": record.get("new_deaths", 0)
                    }

                    # Include vaccinations if requested
                    if include_vaccinations:
                        result_entry["total_vaccinations"] = record.get("total_vaccinations", 0)
                        result_entry["new_vaccinations"] = record.get("new_vaccinations", 0)

                    results.append(result_entry)

            return results

        except FileNotFoundError:
            logging.error(f"JSON file not found: {self.json_path}")
            return []
        except json.JSONDecodeError as e:
            logging.error(f"Error parsing JSON file: {e}")
            return []
