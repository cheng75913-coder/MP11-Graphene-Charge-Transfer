# CP2K Input Files

## Description
This directory contains CP2K input files divided into two subfolders, designed for Density Functional Theory (DFT) structural relaxation, and subsequent single-point calculations with Projection Operator Diabatization (POD) analysis.

**Requirements:** These calculations require CP2K version 2025.2 or later.

## Usage
The CP2K input files reference topology data from separate `.xyz` files located in the same directory.

* **Structural Relaxation:** Requires an `initial.xyz` file. Use the starting structures provided in the `../1_Structures` directory.
* **Single-Point Calculation:** Requires a `final.xyz` file. Copy the structure from the last frame of the structural relaxation trajectory and paste it into this file.

To execute CP2K with MPI parallelization, run the following command:
```bash
mpirun -np <cores> cp2k.popt mpg.inp | tee mpg.out
```

## Outputs
Depending on the calculation run, the following files will be generated:

* From Structural Relaxation: Generates an .xyz trajectory file. The last frame of this trajectory represents the relaxed structure, which is required for the subsequent single-point calculation.

* From Single-Point Calculation & POD Analysis: Produces an .out logfile, an .elcoup data file containing electronic couplings, and .cube files for the Frontier Molecular Orbitals (FMOs) involved in the electron transfer.

## Example Run
Sample initial.xyz and final.xyz files for the C1 conformation are already provided in the respective subdirectories to facilitate an initial test run.

To test other configurations, simply replace these files with different conformations from the ../1_Structures directory, or with structures obtained after a relaxation run.