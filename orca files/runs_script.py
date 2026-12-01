"""
get .inp file from input-files folder, run orca x.inp > x.out to a created temp output folder, get the bond angle, angle(for h2o) and runtime.
"""
import glob
import shutil
from pathlib import Path
import tempfile
import subprocess
import pandas as pd
from calc import calc_xyz,calc_out

out_files = Path("./output-files")
out_files.mkdir(exist_ok=True)
orca_path = "C:/ORCA_6.1.1/orca.exe"
inp_files = glob.glob('./input-files/*.inp')

rows = []

for inp_file in inp_files:
    molecule, method, basis = Path(inp_file).stem.split("-", 2)
    if Path(inp_file).stem.startswith("N2"):
        with tempfile.TemporaryDirectory() as temp:
            print(f"CURRENT JOB: {molecule} {method} {basis}")
            shutil.copy(inp_file, temp)
            inp_path = Path(temp) / Path(inp_file).name
            out_path = Path(temp) / (Path(inp_file).stem + ".out")
            with open(out_path, "w") as out:
                try:
                    subprocess.run([orca_path, inp_path], stdout=out, cwd=temp, timeout=300)
                except(subprocess.TimeoutExpired):
                    print(f"Timeout on {Path(inp_file).name}")
                    rows.append("")
                    continue
            xyz_path = Path(temp) / (Path(inp_file).stem + '.xyz')
            if xyz_path.exists():
                results = calc_xyz(xyz_path, molecule)
                outresults = calc_out(out_path)
                rows.append({"molecule": molecule, "method": method, "basis": basis, **results, **outresults})
            shutil.copy(out_path, out_files)
                    

pd.DataFrame(rows).to_csv("results.csv", index=False)