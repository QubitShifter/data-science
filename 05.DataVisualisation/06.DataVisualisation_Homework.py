import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import re
import os
import scipy.stats as st



pd.set_option('display.max_columns', None)
pd.set_option('display.width', 200)
pd.set_option('display.precision', 2)

Spotify_dataset = pd.read_csv("lab/Most_Streamed_Spotify_Songs_2024.csv")


print(Spotify_dataset.shape)
