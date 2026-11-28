from pathlib import Path

import pandas as pd


LAB_FOLDER = Path(__file__).resolve().parent
INPUT_FILE = LAB_FOLDER / "data" / "messy_sales.csv"
OUTPUT_FILE = LAB_FOLDER / "data" / "clean_sales.csv"


if __name__ == "__main__":
    # Exercise 1
    df = pd.read_csv(INPUT_FILE)

    # Data quality issues observed in the raw data:
    # - Customer ID has 362 missing values 7.54% of total
    # - Region has 111 missing values 2.31% of total
    # - Quantity Sold has 94 missing values 1.96% of total
    # - Unit Price is read as a string because values include "$"; it should be numeric.
    # - Order Date is read as a string and includes inconsistent date formats and "TBD".
    print("Original data:")
    df.info()
    print("\nMissing values:")
    print(df.isnull().sum())

    # Exercise 2
    df.columns = df.columns.str.lower().str.replace(" ", "_")
    print("\nUpdated column names:")
    print(df.columns.tolist())

    # Exercise 3
    print("\nShape before handling missing values:", df.shape)
    # Keep these orders while marking unavailable category/customer details without guessing values.
    df["region"] = df["region"].fillna("Unknown")
    df["customer_id"] = df["customer_id"].fillna("Unknown")
    df["quantity_sold"] = pd.to_numeric(df["quantity_sold"], errors="coerce")
    # Mean imputation preserves identifiable orders for aggregate analysis, but the value is estimated.
    df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].mean())
    # Without an ID or date, an order cannot be traced or assigned to a reporting period.
    df = df.dropna(subset=["order_id", "order_date"])
    print("Shape after handling missing values:", df.shape)

    # Exercise 4
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    print("Order dates converted to NaT:", df["order_date"].isna().sum())
    # Unparseable dates cannot be assigned to a reporting period, so discard those rows.
    df = df.dropna(subset=["order_date"])
    df["unit_price"] = (
        df["unit_price"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )
    # Use the average price rather than zero so a missing price does not understate revenue.
    df["unit_price"] = df["unit_price"].fillna(df["unit_price"].mean())
    # Zero-quantity rows do not represent sales, so exclude them from revenue analysis.
    df = df[df["quantity_sold"] > 0]
    df["quantity_sold"] = df["quantity_sold"].astype(int)
    # Lab 15 charts
    df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
    print("\nColumn data types:")
    print(df.dtypes)

    # Exercise 5
    print("\nDuplicate rows:", df.duplicated().sum())
    print("Shape before removing duplicates:", df.shape)
    # Repeated records would count the same order more than once in sales totals.
    df = df.drop_duplicates()
    print("Shape after removing duplicates:", df.shape)

    # Exercise 6
    # Negative minimum revenue represents real returns; keep those refunds in the data.
    # The 9,999 maximum quantity is a placeholder, far above typical order quantities.
    print("\nCleaned data summary:")
    print(df.describe())
    # Remove 9,999 quantities because they are manually entered placeholders, not real orders.
    print("\nShape before dropping placeholder quantities:", df.shape)
    df = df[df["quantity_sold"] != 9999].reset_index(drop=True)
    print("Shape after dropping placeholder quantities:", df.shape)

    # Exercise 7
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved cleaned data to {OUTPUT_FILE}")

    reloaded_df = pd.read_csv(OUTPUT_FILE)
    print("\nReloaded from CSV without date parsing:")
    reloaded_df.info()

    reloaded_df = pd.read_csv(OUTPUT_FILE, parse_dates=["order_date"])
    print("\nReloaded from CSV with order_date parsed:")
    reloaded_df.info()

#AI clarification - CoPilot AI was utilized to assist in completing the lab


# 1. Filling missing quantity, because it might not reflect a particular order, and before
#    using it on real data, I will check first on why some values could be missing, the
#    distribution of product, etc.

# 2. Yes. The comments now explain why missing categories are marked Unknown, why mean values are
#    estimates, why unidentifiable or undated orders are dropped, and why duplicate rows are removed.
#
# 3. The maximum quantity of 9,999 was unexpected compared with the median of 3; it is a placeholder
#    that would greatly inflate revenue. What is weirder is when negative revenue appeared at one point.
#