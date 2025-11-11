from func_Convert_to_kg import load_and_prepare_data
import matplotlib.pyplot as plt
import seaborn as sns


coffee_data = load_and_prepare_data()
filtered_data = coffee_data.dropna(subset=["Bag.Weight [kg]", "Country.of.Origin"])

# Plot
plt.figure(figsize=(14, 6))
sns.set(style="whitegrid")

sns.boxplot(
    data=filtered_data,
    x="Country.of.Origin",
    y="Bag.Weight [kg]",
    palette="pastel"
)
plt.ylim(0, 100)

plt.title("Distribution of Bag Weight by Country", fontsize=14)
plt.xlabel("Country of Origin")
plt.ylabel("Bag Weight [kg]")
plt.xticks(rotation=90)
plt.tight_layout()
plt.grid(True)
plt.show()
