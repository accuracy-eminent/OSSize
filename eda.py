
# %%
import pandas as pd
import numpy as np
import duckdb as db
import re
from plotnine import ggplot, geom_line, geom_col, aes, theme_bw, labs
from file_loader import process_txt, process_df, filenames

# %%
# Load in all files with info and process them


df_dict = {k: process_txt(v) for k, v in filenames.items()}

nt31 = df_dict["nt31"]
nt351 = df_dict["nt351"]
nt4 = df_dict["nt4"]
win2k = df_dict["win2k"]
winxp = df_dict["winxp"]
win8 = df_dict["win8"]
vista = df_dict["vista"]
win11 = df_dict["win11"]

for _, df in df_dict.items():
    process_df(df)

# %%
# What is the total size for each OS
for name, df in df_dict.items():
    print(f"===\nOS: {name}")
    print(f"Total size: {df.msize.sum():,.0f} MB")
    print("Size grouped by extension:")
    top_extensions = (100 * df.groupby('cor_ext').sum().msize.sort_values(ascending=False) / df.msize.sum())[0:10]
    print(top_extensions)
    print(f"Total: {top_extensions.sum():.0f}%")

# %%
# Plot the total size for each OS
plot_dfs = []
for name, df in df_dict.items():
    tmp_df = (
        df.groupby('cor_ext')
        .sum()
        .filter(['cor_ext', 'msize'])
        .reset_index()
        .sort_values('msize',ascending=False)
        .assign(OS=name)
    )
    top_exts = (
        tmp_df
        .sort_values('msize',ascending=False)
        .head(5)
        ['cor_ext']
    )
    tmp_df['cor_ext'] = tmp_df['cor_ext'].map({ext:ext for ext in top_exts.tolist()})
    plot_dfs.append(tmp_df)
plot_df = pd.concat(plot_dfs)
(
    ggplot(plot_df, aes(x='OS', y='msize', fill='cor_ext'))
    + geom_col(position='stack')
    + theme_bw()
    + labs(title='OS Size by extension', x='Extension', y='Size (MB)')
)

# %%
# What is the total size of Windows NT 3.51?
print(f"Total size for NT 3.51 in MB: {nt351['msize'].sum()}")
(
    nt351
    .sort_values('msize', ascending=False)
    .head(50)
)
 
# %%
# What files are in NT4 that are not in NT 3.51?
(
    db
    .sql("SELECT a.path, a.msize, a.fname FROM nt4 a LEFT JOIN nt351 b ON a.fname_short = b.fname_short WHERE b.path IS NULL")
    .df()
    .sort_values('msize', ascending=False)
    .head(50)
)

# %%
# What files are in Vista but not XP
(
    db
    .sql("SELECT a.path, a.msize, a.fname FROM vista a LEFT JOIN winxp b ON a.fname_short = b.fname_short WHERE b.path IS NULL")
    .df()
    .sort_values('msize', ascending=False)
    .head(50)
)

# %%
# Find DLLs in Vista, not in XP
(
    db
    .sql("SELECT a.path, a.fsize, a.fname, a.ext FROM vista a LEFT JOIN winxp b ON a.fname_short = b.fname_short WHERE b.path IS NULL")
    .df()
    .query('not path.str.contains("winsxs")')
    .query('ext.str.contains("dll")')
    .assign(size=lambda x: x['fsize'].apply(lambda y: y/1e6))
    .sort_values('size')
    .tail(50)
)

# %%
# .NET DLLs in Vista but not XP
(
    db
    .sql("SELECT a.path, a.fsize, a.fname, a.ext FROM vista a LEFT JOIN winxp b ON a.fname_short = b.fname_short WHERE b.path IS NULL")
    .df()
    .query('not path.str.contains("winsxs")')
    .query('ext.str.contains("dll")')
    .query('fname.str.contains("system.")')
    .assign(size=lambda x: x['fsize'].apply(lambda y: y/1e6))
    .sort_values('size')
    .sum()
)
# %%
# Files in Vista, excluding WinSxS, grouped by extension
(
    vista
    .drop_duplicates("fname")
    .query('not path.str.contains("winsxs")')
    .assign(size=lambda x: x['fsize'].apply(lambda y: y/1e6))
    .groupby('ext')
    .sum()
    .sort_values('size', ascending=False)
    .head(50)
)

# %%
# Files in Vista but not XP, grouped by extension
(
    db
    .sql("SELECT a.path, a.msize, a.fname, a.ext FROM vista a LEFT JOIN winxp b ON a.fname_short = b.fname_short WHERE b.path IS NULL")
    .df()
    .groupby('ext')
    .sum()
    .sort_values('msize', ascending=False)
    .filter(['ext','msize'])
    .head(50)
)

# %%
# DLLs in Vista but not XP
(
    db
    .sql("SELECT a.path, a.msize, a.fname, a.ext FROM vista a LEFT JOIN winxp b ON a.fname_short = b.fname_short WHERE b.path IS NULL AND a.ext='dll'")
    .df()
    .sort_values('msize', ascending=False)
    .filter(['ext','msize', 'fname', 'path'])
    .head(50)
)

# %%
# Files in Win11, excluding WinSxS, grouped by extension
(
    win11
    .drop_duplicates("fname")
    .query('not path.str.contains("winsxs")')
    .assign(size=lambda x: x['fsize'].apply(lambda y: y/1e6))
    .groupby('ext')
    .sum()
    .sort_values('size', ascending=False)
    .filter(['ext','size'])
    .head(50)
)
# %%
# Files in Win11 but not Vista
(
    db
    .sql("SELECT a.path, a.fsize, a.fname FROM win11 a LEFT JOIN win8 b ON a.fname_short = b.fname_short WHERE b.path IS NULL")
    .df()
    .assign(size=lambda x: x['fsize'].apply(lambda y: y/1e6))
    .sort_values('size', ascending=False)
    .drop_duplicates('fname')
    .drop_duplicates('size')
    .head(50)
)
# %%
# Sample of DLLs in Win11 but not Win8
(
    db
    .sql("SELECT a.path, a.msize, a.fname, a.ext FROM win11 a LEFT JOIN win8 b ON a.fname_short = b.fname_short WHERE b.path IS NULL AND a.ext='dll'")
    .df()
    .sort_values('msize', ascending=False)
    .filter(['ext','msize', 'fname', 'path'])
    .sample(n=30)
)
# %%
