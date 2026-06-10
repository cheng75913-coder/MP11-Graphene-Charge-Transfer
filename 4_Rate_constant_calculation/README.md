# Rate Constant Calculation Tool

## Description
The `RC.py` script automates the extraction of orbital energies and electronic couplings from CP2K output files (`.out` and `.elcoup`). It processes this data and copies it directly into the `rate_constant.xlsx` workbook to enable rate constant calculations. 

**Requirements:** This script requires Python 3.13. It utilizes Python's built-in `os` library, as well as the `pandas` and `openpyxl` packages.

## Usage
Copy the `.out` and `.elcoup` files generated from the POD analysis to the current directory and execute the script:
```bash
python RC.py
```

## Outputs
After the data is successfully transferred, the `rate_constant.xlsx` workbook will automatically generate the following in the `eta-k` worksheet:
* k_0 
* k_max
* An eta-k plot

## Example Run
Sample CP2K output files from a C1 conformation calculation are available to download via this [Google Drive link](https://drive.google.com/file/d/1Bm2FbtHBNyJZIazr2a1ItxY_fo3YMQJ5/view?usp=sharing). To initiate the example run, download the files, copy them into the same directory, and execute the script.

* `mpg.out`
* `mpg-ET_BL1-2-1_0.elcoup`