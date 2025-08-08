import pandas as pd

class DataTransformer:
    def clean_and_transform(self, raw_data):
        df = pd.DataFrame(raw_data)

        # Ensure date is datetime
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df = df.dropna(subset=['date'])

        # Convert numeric columns
        numeric_cols = [
            'total_cases', 'new_cases',
            'total_deaths', 'new_deaths',
            'total_vaccinations', 'new_vaccinations'
        ]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

        # Always calculate new values if missing or zero
        df = df.sort_values(['country_name', 'date'])

        def calculate_daily(df, total_col, new_col):
            if total_col in df.columns:
                df[new_col] = df.groupby('country_name')[total_col].diff().fillna(0).astype(int)
                df[new_col] = df[new_col].apply(lambda x: max(x, 0))  # avoid negatives

        calculate_daily(df, 'total_cases', 'new_cases')
        calculate_daily(df, 'total_deaths', 'new_deaths')
        calculate_daily(df, 'total_vaccinations', 'new_vaccinations')

        # Rename columns
        df = df.rename(columns={'date': 'report_date', 'country': 'country_name'})

        # Drop duplicates
        df = df.drop_duplicates(subset=['report_date', 'country_name'])

        return df
