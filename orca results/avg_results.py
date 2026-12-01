import pandas as pd

files = ["results1.csv", "results2.csv", "results3.csv"]
df_list = [pd.read_csv(f) for f in files]
df_all = pd.concat(df_list, ignore_index=True)
df_averaged = df_all.groupby(["molecule", "method", "basis"]).mean(numeric_only=True)

df_averaged = df_averaged.reset_index()
df_averaged.to_csv("results_avg.csv", index=False)