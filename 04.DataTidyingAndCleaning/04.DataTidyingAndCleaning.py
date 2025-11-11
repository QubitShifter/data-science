import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import re
import os
import pandas as pd

import pandas as pd

coffee_data = pd.read_csv("lab/merged_data_cleaned.csv")
print(coffee_data)
#print(coffee_data.columns)
#print(coffee_data.shape)
#print(coffee_data.dtypes)

"""
def snake_case(column):
    return(
        column.replace('-', '_')
              .replace(' ', '_')
              .replace('.', '_')
              .lower()
    )


coffee_data.columns = [snake_case(column) for column in coffee_data.columns]
#print(coffee_data.collumns)

cols = list(coffee_data.columns)
for i in range(0, len(cols), 5):
    print(cols[i:i+5])

print(coffee_data["Bag.Weight"])
print(coffee_data["Bag.Weight"].isna())
print("--------------")
for value, missing in zip(coffee_data["Bag.Weight"], coffee_data["Bag.Weight"].isna()):
    print(f"{value} -> Missing: {missing}")
print("--------------")
print(coffee_data["Bag.Weight"].isna().any())

print(coffee_data["Bag.Weight"].apply(lambda x: f"{x} -> Missing: {pd.isna(x)}"))

"""""
print(coffee_data.columns)
print("-----------------")

print(coffee_data["Country.of.Origin"].unique())
print("-----------------")

print(coffee_data["Bag.Weight"].unique())


import pandas as pd
import re

def to_kg(value):
    if pd.isna(value):
        return None

    # convert to string and clean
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

coffee_data["Bag.Weight [kg]"] = coffee_data["Bag.Weight"].apply(to_kg)
print(coffee_data[["Bag.Weight", "Bag.Weight [kg]"]])#.head(10))