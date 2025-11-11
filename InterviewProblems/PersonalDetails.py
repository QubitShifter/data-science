import numpy as np
import pandas as pd
import math


def explanatory_analysis(charges_data_path: str, personal_data_path: str, plan_data_path: str):
    """
    Implements the 7-step task and returns the 6 requested outputs.
    """

    # ---- 1) Read all datasets ----
    charges = pd.read_csv(charges_data_path)
    personal = pd.read_csv(personal_data_path)
    plan = pd.read_csv(plan_data_path)

    # ---- 2) Fill missing monthlyCharges with trimmed mean (10% tails removed), rounded UP ----
    # Compute on non-null values: sort -> drop 10% lowest & 10% highest -> mean
    vals = charges["monthlyCharges"].dropna().astype(float).sort_values().to_numpy()
    cut = int(len(vals) * 0.10)
    trimmed = vals[cut: len(vals) - cut] if len(vals) - 2*cut > 0 else vals
    trimmed_mean = trimmed.mean() if trimmed.size else 0.0

    # Rounding to nearest higher
    monthly_charges_mean = int(math.ceil(trimmed_mean))

    # Filling up the 'monthlyCharges' NaNs with that integer mean
    charges["monthlyCharges"] = pd.to_numeric(charges["monthlyCharges"], errors="coerce")
    charges["monthlyCharges"] = charges["monthlyCharges"].fillna(monthly_charges_mean)

    # Then fill totalCharges NaNs with monthlyCharges * tenure
    charges["tenure"] = pd.to_numeric(charges["tenure"], errors="coerce").fillna(0).astype(int)
    charges["totalCharges"] = pd.to_numeric(charges["totalCharges"], errors="coerce")
    charges["totalCharges"] = charges["totalCharges"].fillna(charges["monthlyCharges"] * charges["tenure"])

    # ---- 3) tenureBinned: (0,24], (24,48], (48,60], (60, Inf] ----
    bins = [0, 24, 48, 60, np.inf]
    labels = ["group1", "group2", "group3", "group4"]
    charges["tenureBinned"] = pd.cut(
        charges["tenure"].astype(float),
        bins=bins, labels=labels, right=True, include_lowest=False
    )

    # ---- 4) Churn rate as integer percentage ----
    # Map typical yes/no values to 1/0 and take the mean
    churn_map = charges["churn"].astype(str).str.strip().str.lower().map({"yes": 1, "no": 0})
    churn_pct = int(round(100 * churn_map.mean()))

    # Keep a copy of the updated charges
    charges_data_updated = charges.copy()

    # ---- 5) Joins: inner charges ⨝ personal on customerID, then left join plan ----
    merged = charges_data_updated.merge(personal, on="customerID", how="inner")
    data_merged = merged.merge(plan, on="customerID", how="left")

    # ---- 6) % of customers older than 60 (rounded) ----
    age = pd.to_numeric(data_merged["age"], errors="coerce")
    pct_age_above_60 = int(round(100 * (age > 60).mean()))

    # ---- 7) Dictionary of counts for InternetService ----
    # (The prompt uses 'internetService' in step 7 but 'InternetService' in schema,
    #  so we support either just in case.)
    colname = "InternetService" if "InternetService" in data_merged.columns else "internetService"
    internet_service_counts = data_merged[colname].value_counts(dropna=True).to_dict()

    # ---- Return all requested outputs ----
    return {
        "monthly_charges_mean": monthly_charges_mean,
        "charges_data_updated": charges_data_updated,
        "churn_pct": churn_pct,
        "data_merged": data_merged,
        "pct_age_above_60": pct_age_above_60,
        "internet_service_counts": internet_service_counts,
    }


def print_missing_simple(df, name):
    print(f"\n=== {name} ===")
    print("shape:", df.shape)
    # columns with missing values (count only)
    miss = df.isna().sum()
    miss = miss[miss > 0]
    if len(miss) == 0:
        print("missing per column: none")
    else:
        print("missing per column:")
        for col, cnt in miss.items():
            print(f"  {col}: {cnt}")
    # how many rows have at least one missing value
    rows_any_na = int(df.isna().any(axis=1).sum())
    print("rows with ANY missing:", rows_any_na)




if __name__ == "__main__":
    # Paths
    charges_path = "./data/charges_data.csv"
    personal_path = "./data/personal_data.csv"
    plan_path = "./data/plan_data.csv"

    # RAW (before filling or merging)
    raw_charges  = pd.read_csv(charges_path)
    raw_personal = pd.read_csv(personal_path)
    raw_plan     = pd.read_csv(plan_path)

    print_missing_simple(raw_charges,  "charges_data (RAW)")
    print_missing_simple(raw_personal, "personal_data (RAW)")
    print_missing_simple(raw_plan,     "plan_data (RAW)")

    # Run your analysis
    result = explanatory_analysis(charges_path, personal_path, plan_path)

    # AFTER (on merged + filled data)
    merged = result["data_merged"]
    print_missing_simple(merged, "data_merged (AFTER joins & fills)")

    # Keep your existing summary prints
    print("\n=== SUMMARY ===")
    print("Trimmed monthly charges mean:", result["monthly_charges_mean"])
    print("Churn rate (%):", result["churn_pct"])
    print("Percentage of customers age > 60:", result["pct_age_above_60"])
    print("Internet service counts:", result["internet_service_counts"])

    print("\nUpdated charges_data (first 5 rows):")
    print(result["charges_data_updated"].head().to_string(index=False))

    print("\nMerged data (first 5 rows):")
    print(merged.head().to_string(index=False))

