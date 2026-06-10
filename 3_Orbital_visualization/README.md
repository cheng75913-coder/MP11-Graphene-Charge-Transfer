# Orbital Visualization Tool

## Description
The `plot.sh` script automates the VMD visualization of MP11 and graphene orbitals involved in electron transfer. It generates the visualization using the relaxed structure of the system (`final.xyz`) and `.cube` orbital files obtained from CP2K POD analysis. 

During execution, `plot.sh` calls the `pdb.py` script to segment the system for plotting, utilizing plotting parameters defined in the `plot.vmd` file. 

**Requirements:** This tool requires Python 3.13 and VMD 1.9.3 (64-bit) running on a Linux operating system. 

## Usage
To make the script executable and run the tool, use the following commands in your terminal:
```bash
chmod +x plot.sh
./plot.sh
```
*Note: Loading `.cube` files may take a few minutes due to their large file sizes.*

## Outputs
After running the `plot.sh` script, an orbital plot of the system will be generated and shown in the VMD display window. 

To render a high-resolution `.bmp` image of the current display, execute the following command in the VMD terminal:

```bash
render Tachyon vmdscene.dat "/usr/local/lib/vmd/tachyon_LINUXAMD64" -aasamples 36 %s -format BMP -o full.bmp -res 5500 3000
```

## Example Run

Sample CP2K output files from a C1 conformation calculation are available to download via this [Google Drive link](https://drive.google.com/file/d/1jANExb17bTNhextjlH0anDzvf1keaVAV/view?usp=sharing). To initiate the example run, download the files, copy them into the same directory, and execute the script.

* `final.xyz` ——System structure after DFT relaxation

* `mpg-BWF_1_00357_2-1_0.cube`  ——MP-11 LUMO

* `mpg-BWF_2_01024_2-1_0.cube`  ——Graphene HOMO
