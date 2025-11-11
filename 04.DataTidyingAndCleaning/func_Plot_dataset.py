# plot_weight_outliers.py
import matplotlib.pyplot as plt
import seaborn as sns
from func_Convert_to_kg import load_and_prepare_data

def plot_bag_weight_outliers(df):
    q1 = df["Bag.Weight [kg]"].quantile(0.25)
    q3 = df["Bag.Weight [kg]"].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    df["is_outlier"] = ~df["Bag.Weight [kg]"].between(lower_bound, upper_bound)

    plt.figure(figsize=(12, 6))
    sns.scatterplot(
        data=df,
        x=df.index,
        y="Bag.Weight [kg]",
        hue="is_outlier",
        palette={True: "red", False: "green"},
        alpha=0.7
    )
    plt.title("Bag Weight [kg] with Outliers Highlighted")
    plt.xlabel("Index")
    plt.ylabel("Weight (kg)")
    plt.legend(title="Outlier")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# Optional: Run if executed directly
if __name__ == "__main__":
    df = load_and_prepare_data("lab/merged_data_cleaned.csv")
    plot_bag_weight_outliers(df)
