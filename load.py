#load.py
from sqlalchemy import create_engine, URL

from config import DB_CONFIG


def load(df, table_name="food_orders"):
    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        database=DB_CONFIG["database"]
    )

    engine = create_engine(connection_url)

    try:
        with engine.begin() as connection:
            df.to_sql(
                name=table_name,
                con=connection,
                if_exists="replace",
                index=False
            )

        print(f"Loaded {len(df)} rows into '{table_name}'.")

    finally:
        engine.dispose()