# Benchmarking Electronic-Structure Methods and Basis Sets for Small-Molecule Geometry Optimization in ORCA

## The Scripts

`input_scripts.py` generates the input files for ORCA and places them in the input-files folder.

`runs_script.py` automates running the jobs and places the .out files into the output-files folder.

`calc.py` extracts various data from the output files and writes to results.csv.

`avg_results.py` averages the values in three results files placed in the orca results folder and writes the averaged results to `avg_results.py`. (This requires a manual process of moving the results.csv file after each of the three runs into the orca results folder and renaming it into results1.csv, results2.csv and results3.csv respectively.)

`error_calc.py` calculates the bond-length and angle errors and creates signed bond-length error and accuracy vs cost figures and mean absolute error and water angle error tables.

## Input and output files

The ORCA input and output files can be found in input-files and output-files in the orca files directory.

## Report

`orca_benchmark_report.pdf` is the report on the benchmark.