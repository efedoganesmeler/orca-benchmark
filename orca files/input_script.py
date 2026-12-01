from pathlib import Path

molecules_exp = {
    "H2":  [("H", 0.0, 0.0, 0.0), ("H", 0.0, 0.0, 0.7414)],
    "H2O": [("O", 0.0, 0.0, 0.1173), ("H", 0.0, 0.7572, -0.4692), ("H", 0.0, -0.7572, -0.4692)],
    "HF":  [("F", 0.0, 0.0, 0.0), ("H", 0.0, 0.0, 0.9168)],
    "N2":  [("N", 0.0, 0.0, 0.5488), ("N", 0.0, 0.0, -0.5488)],
    "CO":  [("C", 0.0, 0.0, 0.0), ("O", 0.0, 0.0, 1.1282)],
}

molecules_tweaked = {
    "H2":  [("H", 0.0, 0.0, 0.0), ("H", 0.0, 0.0, 0.8)],
    "H2O": [("O", 0.0, 0.0, 0.1173), ("H", 0.0, 0.85, -0.4692), ("H", 0.0, -0.85, -0.4692)],
    "HF":  [("F", 0.0, 0.0, 0.0), ("H", 0.0, 0.0, 1.0)],
    "N2":  [("N", 0.0, 0.0, 0.60), ("N", 0.0, 0.0, -0.56)],
    "CO":  [("C", 0.0, 0.0, 0.0), ("O", 0.0, 0.0, 1.24)],
}

methods = ["HF","B3LYP","MP2"]
basis_sets = ["STO-3G","def2-SVP","def2-TZVP"]

Path("./input-files").mkdir(exist_ok=True)

for name, atoms in molecules_tweaked.items():
    for method in methods:
        for basis_set in basis_sets:
            with open(f"input-files/{name}-{method}-{basis_set}.inp", "w", encoding="utf-8") as f:
                f.writelines([f"! {method} {basis_set} Opt\n",
                               "* xyz 0 1\n"])
                for element,x,y,z in atoms:
                    f.write(f"{element} {x:.4f} {y:.4f} {z:.4f}\n")
                f.write("*\n")
