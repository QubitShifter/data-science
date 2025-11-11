from  pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


class AnalysisDataAndLinearRegressions:
    def __init__(self):
        self.version = 1

    def analysis_linear_regression(self, relative_path: str = "data/suppliers.csv"):
        script_dir = Path(__file__).resolve().parent
        data_path = script_dir / relative_path

        if not data_path.exists():
            raise FileNotFoundError(f"file is not found: {data_path}\nCWD={Path.cwd()}")

        suppliersDataSet = pd.read_csv(data_path)

        #_house_2bath_4beth = (suppliersDataSet["Bathroom"] == 2) & (suppliersDataSet["Bedroom"] == 4)
        #_tax_subset = suppliersDataSet.loc[_house_2bath_4beth, "Tax"].dropna()


        print(suppliersDataSet.columns)
        #print(suppliersDataSet.head(5))
        #print(_house_2bath_4beth)
        return suppliersDataSet

    def _listwise_deletion(self, data: pd.DataFrame):

        return data.dropna()


# ---------------------------
# Run the analysis
# ---------------------------
if __name__ == "__main__":
    analysis = AnalysisDataAndLinearRegressions()
    df = analysis.analysis_linear_regression("data/suppliers.csv")
