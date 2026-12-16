import pandas as pd
from ucimlrepo import fetch_ucirepo

bank_marketing = fetch_ucirepo(id=222)
X = bank_marketing.data.features
y = bank_marketing.data.targets

df = pd.concat([X, y], axis=1)

print("Shape (rows, columns):", df.shape)
print("\nTarget 'y' value counts:")
print(df["y"].value_counts(dropna=False))

baseline_conversion_rate = (df["y"].str.lower() == "yes").mean() * 100
print(f"\nBaseline Conversion Rate: {baseline_conversion_rate:.2f}%")

# 4. Inspect columns & missing values
print("\nColumns & Data Types:")
print(df.dtypes)
print("\nMissing values per column:")
print(df.isnull().sum()[df.isnull().sum() > 0])

# Helper function for conversion rate by any column
def conversion_by_group(data, col, min_count=100):
    summary = (
        data.assign(converted=data["y"].str.lower() == "yes")
        .groupby(col, dropna=False)["converted"]
        .agg(total_customers="count", conversions="sum", conversion_rate=lambda s: s.mean() * 100)
        .sort_values("conversion_rate", ascending=False)
    )
    summary["conversion_rate"] = summary["conversion_rate"].round(2)
    return summary[summary["total_customers"] >= min_count]

# 5. Conversion rate by job and education
if "job" in df.columns:
    print("\nConversion Rate by Job (min 100 customers):")
    print(conversion_by_group(df, "job", min_count=100))

if "education" in df.columns:
    print("\nConversion Rate by Education (min 100 customers):")
    print(conversion_by_group(df, "education", min_count=100))

# 6. Fill missing categorical values cleanly as "unknown" for analysis
df_clean = df.copy()
for col in ["job", "education", "contact", "poutcome"]:
    df_clean[col] = df_clean[col].fillna("unknown")

# 7. Conversion rate by previous outcome & contact channel
print("\nConversion Rate by Previous Outcome (poutcome):")
print(conversion_by_group(df_clean, "poutcome", min_count=1))

print("\nConversion Rate by Contact Channel (contact):")
print(conversion_by_group(df_clean, "contact", min_count=1))

# 8. Conversion rate by age buckets
age_bins = [17, 25, 35, 45, 55, 65, 120]
age_labels = ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
df_clean["age_group"] = pd.cut(df_clean["age"], bins=age_bins, labels=age_labels)

print("\nConversion Rate by Age Group:")
print(conversion_by_group(df_clean, "age_group", min_count=1))

# 9. Conversion rate by campaign contact count buckets
campaign_bins = [0, 1, 2, 3, 5, 100]
campaign_labels = ["1 call", "2 calls", "3 calls", "4-5 calls", "6+ calls"]
df_clean["campaign_bucket"] = pd.cut(df_clean["campaign"], bins=campaign_bins, labels=campaign_labels)

print("\nConversion Rate by Number of Campaign Contacts:")
print(conversion_by_group(df_clean, "campaign_bucket", min_count=1))

# 10. Conversion rate by call duration buckets (in seconds)
duration_bins = [-1, 60, 180, 300, 600, 10000]
duration_labels = ["<1 min", "1-3 min", "3-5 min", "5-10 min", "10+ min"]
df_clean["duration_bucket"] = pd.cut(df_clean["duration"], bins=duration_bins, labels=duration_labels)

print("\nConversion Rate by Call Duration:")
print(conversion_by_group(df_clean, "duration_bucket", min_count=1))


# 11. High-potential segment check (previous success + cellular contact)
high_segment = df_clean[
    (df_clean["poutcome"] == "success") & (df_clean["contact"] == "cellular")
]
high_seg_rate = (high_segment["y"].str.lower() == "yes").mean() * 100
print(f"\nHigh-Potential Segment (poutcome='success' & contact='cellular'):")
print(f"Customers: {len(high_segment)}, Conversion Rate: {high_seg_rate:.2f}%")

# 12. Save clean dataset and key summary table to folder for reporting
df_clean.to_csv("bank_marketing_cleaned.csv", index=False)

job_summary = conversion_by_group(df_clean, "job", min_count=100).reset_index()
job_summary.to_csv("conversion_by_job.csv", index=False)
print("\nSaved 'bank_marketing_cleaned.csv' and 'conversion_by_job.csv' in project folder.")


