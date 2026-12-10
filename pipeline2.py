from pathlib import Path
from sqlalchemy import create_engine, URL, text
from extract import extract
from load import load
from config import DB_CONFIG

def transform_in_database():
    engine = create_engine(URL.create("mysql+pymysql", **{
        "username": DB_CONFIG["user"], "password": DB_CONFIG["password"],
        "host": DB_CONFIG["host"], "port": DB_CONFIG["port"],
        "database": DB_CONFIG["database"]}))
    try:
        with engine.begin() as conn:
            invalid = conn.execute(text("""
                SELECT COUNT(*) FROM (
                    SELECT `Order ID` FROM (SELECT DISTINCT * FROM food_orders_raw) AS d
                    GROUP BY `Order ID`
                    HAVING `Order ID` IS NULL OR COUNT(*) > 1
                ) AS invalid_ids
            """)).scalar()
            if invalid:
                raise ValueError("Missing or conflicting Order IDs.")
            conn.execute(text("DROP TABLE IF EXISTS food_orders_clean"))
            conn.execute(text("""
                CREATE TABLE food_orders_clean AS
                SELECT order_id, customer_id, restaurant_id,
                    order_date_and_time, delivery_date_and_time,
                    order_value, delivery_fee, payment_method, discounts_and_offers,
                    commission_fee, payment_processing_fee, refunds_chargebacks,
                    weather_condition, order_channel,
                    order_value IS NULL AS order_value_missing,
                    delivery_fee IS NULL AS delivery_fee_missing,
                    commission_fee IS NULL AS commission_fee_missing,
                    payment_processing_fee IS NULL AS payment_processing_fee_missing,
                    refunds_chargebacks IS NULL AS refunds_chargebacks_missing,
                    CASE WHEN delivery_date_and_time >= order_date_and_time
                        THEN TIMESTAMPDIFF(SECOND, order_date_and_time, delivery_date_and_time)/60.0
                        ELSE NULL END AS delivery_duration_minutes,
                    ELT(WEEKDAY(order_date_and_time)+1, 'Monday','Tuesday','Wednesday',
                        'Thursday','Friday','Saturday','Sunday') AS order_day,
                    HOUR(order_date_and_time) AS order_hour
                FROM (
                    SELECT `Order ID` AS order_id, `Customer ID` AS customer_id,
                        `Restaurant ID` AS restaurant_id,
                        STR_TO_DATE(`Order Date and Time`, '%Y-%m-%d %H:%i:%s') AS order_date_and_time,
                        STR_TO_DATE(`Delivery Date and Time`, '%Y-%m-%d %H:%i:%s') AS delivery_date_and_time,
                        `Order Value` AS order_value, `Delivery Fee` AS delivery_fee,
                        COALESCE(NULLIF(TRIM(`Payment Method`), ''), 'Unknown') AS payment_method,
                        COALESCE(NULLIF(TRIM(`Discounts and Offers`), ''), 'Unknown') AS discounts_and_offers,
                        `Commission Fee` AS commission_fee,
                        `Payment Processing Fee` AS payment_processing_fee,
                        `Refunds/Chargebacks` AS refunds_chargebacks,
                        COALESCE(NULLIF(TRIM(`Weather Condition`), ''), 'Unknown') AS weather_condition,
                        COALESCE(NULLIF(TRIM(`Order Channel`), ''), 'Unknown') AS order_channel
                    FROM (SELECT DISTINCT * FROM food_orders_raw) AS raw_distinct
                ) AS normalized
            """))
            print("Transformed records:", conn.execute(text(
                "SELECT COUNT(*) FROM food_orders_clean")).scalar())
    finally:
        engine.dispose()

def run_pipeline():
    raw = extract(Path(__file__).resolve().parent / "food_orders.csv")
    load(raw, table_name="food_orders_raw")
    transform_in_database()
    print("ELT pipeline completed successfully!")

if __name__ == "__main__":
    run_pipeline()
