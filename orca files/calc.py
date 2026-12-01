import numpy as np
import re

def calc_xyz(inp_file, molecule):
    elements = []
    coords = []
    with open(inp_file, "r") as f:
        next(f)
        next(f)
        for line in f:
            parts = line.split()
            if not parts:
                continue
            element = parts[0]
            x,y,z = map(float, parts[1:4])
            elements.append(element)
            coords.append([x,y,z])

    coords = np.array(coords)

    if (molecule == 'H2O'): 
        v1 = coords[1]-coords[0]
        v2 = coords[2]-coords[0]
        r1 = np.linalg.norm(v1)
        r2 = np.linalg.norm(v2)
        angle = np.degrees(np.arccos(np.dot(v1,v2)/(r1*r2)))
        return {"r": (r1+r2)/2, "angle": angle, "oh_diff": abs(r1-r2)}

    else:
        return {"r": np.linalg.norm(coords[1]-coords[0]), "angle": None , "oh_diff": None}

def calc_out(out_file):
    with open(out_file) as out:
        text = out.read()
        converged = "THE OPTIMIZATION HAS CONVERGED" in text
        rt_line = text.strip().splitlines()[-1]
        if "TOTAL RUN TIME" in rt_line:
            d,h,m,s,ms = map(int, re.findall(r"\d+", rt_line))
            runtime = d * 86400 + h * 3600 + m * 60 + s + ms/1000
        else:
            runtime = None
        energy_lines = [line for line in text.splitlines() if "FINAL SINGLE POINT ENERGY" in line]
        energy = float(energy_lines[-1].split()[-1]) if energy_lines else None

    return {"runtime": runtime,"converged": converged,"energy": energy}