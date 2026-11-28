import pandas as pd
import re

raw_data_dir = "raw_data"
filenames = {
    'nt31': f"{raw_data_dir}/nt31.txt",
    'nt351': f"{raw_data_dir}/nt351.txt",
    'nt4':  f"{raw_data_dir}/nt4.txt",
    'win2k': f"{raw_data_dir}/win2k.txt",
    'winxp': f"{raw_data_dir}/xpsp3.txt",
    'vista': f"{raw_data_dir}/vista_x86_wim.txt",
    'win8': f"{raw_data_dir}/win8_x86_wim.txt",
    'win11': f"{raw_data_dir}/win11_x64_wim.txt"
}

def process_txt(file):
    out_list = []
    f = open(file, "r")
    for line in f.readlines():
        if re.match(r'^[0-9][0-9][0-9][0-9]-', line):
            # TODO: Handle spaces in filenames
            components = line.split()
            attr = components[2]
            path = " ".join(components[5:]).lower()
            if attr[0] == "D":
                continue
            if components[5] == "files,":
                continue
            if 'SUPPORT/DEBUG' in path:
                continue
            out_list.append({
                'fsize': int(components[3]),
                'path': path
            })
    f.close()
    df = pd.DataFrame(out_list)
    return df

def process_df(df):
    is_nt6 = len([k for k in df.path.to_list() if 'winsxs' in k]) > 0
    if is_nt6:
        df.query('not path.str.contains("winsxs")', inplace=True)
    else:
        df.query('path.str.contains("i386")', inplace=True)
        df.query('not path.str.contains("support/debug")', inplace=True)
    is_multi = len([k for k in df.path.tolist() if '1/windows' in k]) > 0
    if is_multi:
        df.query('path.str.contains("1/")', inplace=True)
    df['fname'] = df.path.apply(lambda x: x.split("/")[-1])
    # Drop the last letter of the filename to match compressed filenames in XP and older, e.g. .EX_ or .DL_
    df['fname_short'] = df.fname.apply(lambda x: x[:-1])
    df['pathname'] = df.path.apply(lambda x: "/".join(x.split("/")[:-1]))
    df['ext'] = df.fname.apply(lambda x: x.split('.')[-1])
    df['fname_size'] = df.fname + df.fsize.astype(str)
    df['msize'] = df['fsize'].apply(lambda y: y/1e6)
    # Correct file extensions for common compressed ones:
    ext_map = {
        'dl_': 'dll', 'ex_': 'exe', 'tt_': 'ttf', 
        'hl_': 'hlp', 'sy_': 'sys', 'in_': 'inf', 
        'nl_': 'nls', 'pp_': 'ppd', 'cp_': 'cpl',
        'fo_': 'fon', 'ft_': 'fts', 'ch_': 'chm',
        'di_': 'dic', 'sw_': 'swf', 'im_': 'ime',
        'bi_': 'bin', 'wm_': 'wma', 'wa_': 'wav'
    }
    df['cor_ext'] = df['ext'].map(ext_map).fillna(df['ext'])
    # Drop duplicate files, e.g. links
    df.drop_duplicates(subset='fname_size', keep='first', inplace=True)
    return df

def process_tasks(filename):
    df = pd.read_csv(filename)
    df["mem"] = df['Mem Usage'].str.replace(r"[^0-9]","",regex=True).astype(int)
    df = df.query("not `Image Name`.str.contains('VBox')")
    return df