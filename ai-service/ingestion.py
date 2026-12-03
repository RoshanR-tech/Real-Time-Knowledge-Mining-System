import pandas as pd
from pathlib import Path


DATA_FILE = Path(__file__).parent / "data" / "mining_data.csv"


def load_data():
    """
    Load mining data from CSV.
    """

    if not DATA_FILE.exists():
        raise FileNotFoundError("Mining dataset not found.")

    df = pd.read_csv(DATA_FILE)

    return df


def validate_data(df):
    """
    Validate required columns.
    """

    required_columns = [
        "timestamp",
        "mine_id",
        "temperature",
        "humidity",
        "methane_level",
        "vibration",
        "pressure",
        "depth",
        "equipment_status",
        "production_rate"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        return False, missing_columns

    return True, []


def preprocess_data(df):
    """
    Clean and preprocess mining data.
    """

    df = df.copy()

    # Convert timestamp
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    # Convert numerical columns
    numerical_columns = [
        "temperature",
        "humidity",
        "methane_level",
        "vibration",
        "pressure",
        "depth",
        "production_rate"
    ]

    for column in numerical_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remove invalid rows
    df = df.dropna()

    # Remove duplicate records
    df = df.drop_duplicates()

    return df


if __name__ == "__main__":

    data = load_data()

    valid, missing = validate_data(data)

    if not valid:
        print("Dataset validation failed.")
        print("Missing columns:", missing)

    else:

        print("Dataset validation successful!")

        clean_data = preprocess_data(data)

        print(f"Original records: {len(data)}")
        print(f"Clean records: {len(clean_data)}")
        print("\nData preview:")
        print(clean_data.head())