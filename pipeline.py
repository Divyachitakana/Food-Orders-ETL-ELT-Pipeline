#pipeline.py
from pathlib import Path

from extract import extract
from transform import transform
from load import load


def run_pipeline():
    file_path = Path(__file__).resolve().parent / "food_orders.csv"

    # Extract
    raw_data = extract(file_path)

    # Transform
    cleaned_data = transform(raw_data)

    # Load
    load(cleaned_data)

    print("ETL pipeline completed successfully!")