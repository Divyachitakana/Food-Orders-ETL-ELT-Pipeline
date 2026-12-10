#transform.py
import pandas as pd


def transform(df):
    df = df.copy()

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Standardize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("/", "_", regex=False)
    )

    # Check that each order has a unique ID
    if df["order_id"].isna().any():
        raise ValueError("Some orders have missing Order IDs.")

    if df["order_id"].duplicated().any():
        raise ValueError("Different records have the same Order ID.")

    # Fill missing categorical values
    categorical_columns = [
        "payment_method",
        "discounts_and_offers",
        "weather_condition",
        "order_channel"
    ]

    for column in categorical_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
            .fillna("Unknown")
        )

    # Convert financial columns to numeric
    numeric_columns = [
        "order_value",
        "delivery_fee",
        "commission_fee",
        "payment_processing_fee",
        "refunds_chargebacks"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

        # Keep missing amounts blank instead of guessing their values
        df[f"{column}_missing"] = df[column].isna()

    # Convert date columns to datetime
    df["order_date_and_time"] = pd.to_datetime(
        df["order_date_and_time"],
        errors="coerce"
    )

    df["delivery_date_and_time"] = pd.to_datetime(
        df["delivery_date_and_time"],
        errors="coerce"
    )

    # Calculate delivery duration in minutes
    df["delivery_duration_minutes"] = (
        df["delivery_date_and_time"]
        - df["order_date_and_time"]
    ).dt.total_seconds() / 60

    # Invalid negative delivery durations become missing
    df.loc[
        df["delivery_duration_minutes"] < 0,
        "delivery_duration_minutes"
    ] = float("nan")

    # Extract useful date features
    df["order_day"] = df["order_date_and_time"].dt.day_name()
    df["order_hour"] = df["order_date_and_time"].dt.hour

    print(f"Transformed shape: {df.shape}")
    return df