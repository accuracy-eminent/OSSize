# %%
import pandas as pd
import numpy as np
import duckdb as db
from file_loader import process_txt, process_df, filenames
from itertools import pairwise

# %%
# Load in all files with info and process them
def process_and_clean(filename):
    return  process_df(process_txt(filename))

df_dict = {k: process_and_clean(v) for k, v in filenames.items()}


# %%
for k1, k2 in pairwise(df_dict):
    old_df = df_dict[k1]
    new_df = df_dict[k2]
    new_files = (
        db
        .sql("SELECT a.path, a.msize, a.fname, a.cor_ext FROM new_df a LEFT JOIN old_df b ON a.fname_short = b.fname_short WHERE b.path IS NULL AND a.fsize > 0")
        .df()
    )
    out_filename = f"{k1}_to_{k2}_new_files.csv"
    new_files.to_csv(out_filename, index=False)
# %%
