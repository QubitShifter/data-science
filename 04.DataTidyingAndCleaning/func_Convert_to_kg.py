import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re

# Load data
coffee_data = pd.read_csv("lab/merged_data_cleaned.csv")

# Convert weights to kg
def to_kg(value):
    if pd.isna(value):
        return None
    unitString = str(value).lower().strip().replace(" ", "")
    if "kg,lbs" in unitString:
        matchValue = re.match(r"([0-9\.]+)", unitString)
        if matchValue:
            return round(float(matchValue.group(1)))
        else:
            return None
    if unitString in ["0", "0kg", "0lbs"]:
        return 0
    matchValue = re.match(r"([0-9\.]+)", unitString)
    if not matchValue:
        return None
    num = float(matchValue.group(1))
    if "kg" in unitString:
        return round(num)
    elif "lbs" in unitString:
        return round(num * 0.453592)
    else:
        return round(num)

def load_and_prepare_data(filepath="lab/merged_data_cleaned.csv"):
    df = pd.read_csv(filepath)
    df["Bag.Weight [kg]"] = df["Bag.Weight"].apply(to_kg)
    return df


coffee_data["Bag.Weight [kg]"] = coffee_data["Bag.Weight"].apply(to_kg)
print(coffee_data[["Bag.Weight", "Bag.Weight [kg]"]].head(10))
