from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


LAB_FOLDER = Path(__file__).resolve().parent
DATA_FILE = LAB_FOLDER / "data" / "clean_sales.csv"
CHART_FOLDER = LAB_FOLDER / "charts"


if __name__ == "__main__":
    CHART_FOLDER.mkdir(exist_ok=True)
    sns.set_theme(style="whitegrid")

    df = pd.read_csv(DATA_FILE)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

    ### Exercise 1: Total revenue by region
    revenue_by_region = (
        df.groupby("region")["revenue"]
        .sum()
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    print(revenue_by_region.to_string(index=False))

    plt.figure(figsize=(9, 6))
    sns.barplot(
        data=revenue_by_region,
        x="region",
        y="revenue",
        hue="region",
        palette="Blues_r",
        legend=False,
    )
    plt.title("Total Revenue by Region")
    plt.xlabel("Region")
    plt.ylabel("Revenue ($)")
    plt.tight_layout()
    plt.savefig(
        CHART_FOLDER / "q1_revenue_by_region.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    top_region = revenue_by_region.iloc[0]
    print(
        f"{top_region['region']} is the top region, with "
        f"${top_region['revenue']:,.2f} in revenue."
    )

    ### Exercise 2: Monthly revenue trend
    df["month"] = df["order_date"].dt.month

    monthly_revenue = df.groupby("month")["revenue"].sum().reindex(range(1, 13), fill_value=0)
    month_names = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]

    plt.figure(figsize=(10, 6))
    plt.plot(
        month_names,
        monthly_revenue.values,
        marker="o",
        linewidth=2,
        color="royalblue",
    )
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue ($)")
    plt.tight_layout()
    plt.savefig(
        CHART_FOLDER / "q2_monthly_trend.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    peak_month_index = monthly_revenue.idxmax()
    peak_month = month_names[peak_month_index - 1]
    average_monthly_revenue = monthly_revenue.mean()
    peak_difference = (
        (monthly_revenue.loc[peak_month_index] - average_monthly_revenue)
        / average_monthly_revenue
        * 100
    )
    print(
        f"{peak_month} had the peak monthly revenue at "
        f"${monthly_revenue.loc[peak_month_index]:,.2f}, which was "
        f"{peak_difference:.1f}% above the average."
    )

    ### Exercise 3: Order size distribution
    median_order = df["revenue"].median()
    mean_order = df["revenue"].mean()

    plt.figure(figsize=(9, 6))
    plt.hist(
        df["revenue"],
        bins=20,
        color="steelblue",
        edgecolor="black",
    )
    plt.axvline(median_order, color="darkorange", linestyle="--", label=f"Median: ${median_order:,.2f}")
    plt.axvline(mean_order, color="seagreen", linestyle="--", label=f"Mean: ${mean_order:,.2f}")
    plt.title("Order Size Distribution")
    plt.xlabel("Revenue ($)")
    plt.ylabel("Number of Orders")
    plt.legend()
    plt.tight_layout()
    plt.savefig(
        CHART_FOLDER / "q3_order_distribution.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    if abs(mean_order - median_order) < 0.05 * median_order:
        skew_description = "approximately symmetric"
        recommendation = "both the mean and median may be useful"
    elif mean_order > median_order:
        skew_description = "right-skewed"
        recommendation = "the median is usually more representative for typical order size"
    else:
        skew_description = "left-skewed"
        recommendation = "the median is usually more representative for typical order size"

    print(
        f"The median order size is ${median_order:,.2f} and the mean is "
        f"${mean_order:,.2f}. The distribution is {skew_description}; "
        f"{recommendation}."
    )

    ##    # Exercise 4: Custom analysis of average order revenue by product category
    average_revenue_by_category = (
        df.groupby("product_category")["revenue"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(10, 6))
    plt.bar(
        average_revenue_by_category.index,
        average_revenue_by_category.values,
        color="seagreen",
    )
    plt.title("Average Order Revenue by Product Category")
    plt.xlabel("Product Category")
    plt.ylabel("Average Revenue ($)")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(
        CHART_FOLDER / "q4_custom.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close()

    top_category = average_revenue_by_category.idxmax()
    top_category_average = average_revenue_by_category.loc[top_category]
    print(
        f"{top_category} has the highest average order revenue at "
        f"${top_category_average:,.2f}; this can help managers identify "
        "which categories attract the largest individual purchases."
    )

    ### Exercise 5: Seaborn version
    # Seaborn is used for the Exercise 1 bar chart. Compared with the original
    # Matplotlib bar chart, it requires less setup and has a cleaner default style.

    ### Exercise 6: Revenue, order count, and average order value by region
    region_summary = df.groupby("region").agg(
        total_revenue=("revenue", "sum"),
        order_count=("revenue", "size"),
    )
    region_summary["average_order_value"] = (
        region_summary["total_revenue"] / region_summary["order_count"]
    )
    print("\nRegion summary:")
    print(region_summary.sort_values("total_revenue", ascending=False).round(2).to_string())

    most_orders_region = region_summary["order_count"].idxmax()
    highest_average_region = region_summary["average_order_value"].idxmax()
    print(
        f"{most_orders_region} has the most orders, with "
        f"{region_summary.loc[most_orders_region, 'order_count']}."
    )
    print(
        f"{highest_average_region} has the highest average order value, at "
        f"${region_summary.loc[highest_average_region, 'average_order_value']:,.2f}."
    )

    ### Exercise 7: Notebook and script file are organized for readability,
    # with section comments and one sentence before or after each chart as needed.
