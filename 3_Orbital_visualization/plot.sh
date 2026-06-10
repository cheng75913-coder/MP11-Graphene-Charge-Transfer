#!/bin/bash

#Prepare input structure. 
python3 pdb.py

# Define the path to your VMD script
VMD_SCRIPT="plot.vmd"

# Define a log file for VMD output (optional)
LOG_FILE="vmd_output.log"

# Run VMD with the default graphical display and execute the script (-e)
# VMD will remain open after the script finishes
vmd -e "$VMD_SCRIPT" 

# Check the exit status of VMD
# Note: The exit status here might just indicate if VMD launched,
# not necessarily if the script itself ran without VMD errors,
# as VMD stays open. Check the log file for VMD command errors.
if [ $? -eq 0 ]; then
    echo "VMD launched and script execution started. Check the VMD window."
else
    echo "Error launching VMD. Check $LOG_FILE for details."
fi
