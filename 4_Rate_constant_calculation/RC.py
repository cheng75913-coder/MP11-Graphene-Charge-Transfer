import pandas as pd
import openpyxl
import os

# ==========================================
# STEP 1: Extract and Combine Data
# ==========================================
def extract_and_combine_data(start_value, end_value, elcoup_match_first_col, mpg_out_file="mpg.out", elcoup_file="mpg-ET_BL1-2-1_0.elcoup", output_file="ET.txt", mpg_out_encoding='utf-8', elcoup_encoding='utf-8'):
    print(f"--- Step 1: Extracting data from {mpg_out_file} and {elcoup_file} ---")
    
    # Clear the output file before appending to avoid duplicate data on multiple runs
    open(output_file, 'w').close()

    with open(output_file, 'a') as outfile:  
        for i in range(start_value, end_value + 1):
            mpg_out_line_found = None
            found_block_2_mpg = False
            try:
                with open(mpg_out_file, 'r', encoding=mpg_out_encoding) as f_mpg:
                    for line in f_mpg:
                        if "State energies (block 2 states)" in line:
                            found_block_2_mpg = True
                            continue
                        if found_block_2_mpg:
                            columns = line.split()
                            if columns and columns[0] == str(i):
                                mpg_out_line_found = line.strip()
                                break
            except FileNotFoundError:
                print(f"Error: File '{mpg_out_file}' not found.")
                return
            except UnicodeDecodeError as e:
                print(f"Error decoding '{mpg_out_file}': {e}")
                return

            elcoup_line_found = None
            try:
                with open(elcoup_file, 'r', encoding=elcoup_encoding) as f_elcoup:
                    for line in f_elcoup:
                        columns = line.split()
                        if len(columns) >= 2 and columns[0] == elcoup_match_first_col and columns[1] == str(i):
                            elcoup_line_found = line.strip()
                            break
            except FileNotFoundError:
                print(f"Error: File '{elcoup_file}' not found.")
                return
            except UnicodeDecodeError as e:
                print(f"Error decoding '{elcoup_file}': {e}")
                return

            if mpg_out_line_found and elcoup_line_found:
                outfile.write(f"{mpg_out_line_found} {elcoup_line_found}\n")
            else:
                if not mpg_out_line_found:
                    print(f"Could not find the line starting with '{i}' after 'State energies (block 2 states)' in '{mpg_out_file}'.")
                if not elcoup_line_found:
                    print(f"Could not find the line with '{elcoup_match_first_col}' in the first column and '{i}' in the second column of '{elcoup_file}'.")
    
    print(f"Data for values from {start_value} to {end_value} processed and saved to '{output_file}'.\n")

# ==========================================
# STEP 2: Convert TXT to Excel
# ==========================================
def convert_txt_to_excel(input_filepath="ET.txt", output_filepath="ET.xlsx"):
    print(f"--- Step 2: Converting {input_filepath} to {output_filepath} ---")
    try:
        df = pd.read_csv(input_filepath, sep=r'\s+', header=None, engine='python')
        df.to_excel(output_filepath, index=False, header=False) 
        print(f"Successfully converted '{input_filepath}' to '{output_filepath}'\n")

    except FileNotFoundError:
        print(f"Error: Input file '{input_filepath}' not found.\n")
    except Exception as e:
        print(f"An error occurred during conversion: {e}\n")

# ==========================================
# STEP 3: Extract MP11 LUMO
# ==========================================
def extract_and_save_constant(source_filename="mpg.out", target_excel="rate_constant.xlsx", sheet_name="Constants", cell_ref="B1"):
    print(f"--- Step 3: Extracting state energy of MP11 LUMO and saving to {target_excel} ---")
    found_block_start = False
    target_value = None

    try:
        # 1. Find the target line and extract the last column
        with open(source_filename, 'r', encoding='utf-8') as f:
            for line in f:
                if "State energies (block 1 states)" in line:
                    found_block_start = True
                    continue  

                if found_block_start:
                    columns = line.split()
                    if columns and columns[0] == "357":
                        target_value = columns[-1]  
                        print(f"Found target line. Extracted value: {target_value}")
                        break  
        
        # 2. Save the extracted value to Excel
        if target_value is not None:
            try:
                wb = openpyxl.load_workbook(target_excel)
            except FileNotFoundError:
                print(f"Error: The destination file '{target_excel}' was not found. Please ensure it exists.")
                return
            
            if sheet_name not in wb.sheetnames:
                wb.create_sheet(sheet_name)
            
            sheet = wb[sheet_name]
            
            try:
                sheet[cell_ref] = float(target_value)
            except ValueError:
                sheet[cell_ref] = target_value 
                
            wb.save(target_excel)
            print(f"Successfully saved '{target_value}' to cell {cell_ref} in '{sheet_name}'.\n")
        else:
            print(f"Error: Could not find line starting with '357' in the specified block of {source_filename}.\n")

    except FileNotFoundError:
        print(f"Error: File '{source_filename}' not found.\n")
    except Exception as e:
        print(f"An error occurred finding or saving the line: {e}\n")

# ==========================================
# STEP 4: Transfer Data (transfer_data.py)
# ==========================================
def transfer_excel_data(source_file="ET.xlsx", destination_file="rate_constant.xlsx", source_sheet_name="Sheet1", destination_sheet_name="Raw_data"):
    print(f"--- Step 4: Transferring data from {source_file} to {destination_file} ---")
    transfer_successful = False
    try:
        source_wb = openpyxl.load_workbook(source_file)
        source_sheet = source_wb[source_sheet_name]

        try:
            destination_wb = openpyxl.load_workbook(destination_file)
        except FileNotFoundError:
            print(f"Error: The destination file '{destination_file}' was not found. Please ensure it exists.")
            return transfer_successful

        if destination_sheet_name in destination_wb.sheetnames:
            destination_sheet = destination_wb[destination_sheet_name]
        else:
            print(f"Error: The sheet '{destination_sheet_name}' was not found in '{destination_file}'.")
            return transfer_successful

        start_row_dest = 2

        for i, row_data in enumerate(source_sheet.iter_rows()):
            for j, cell in enumerate(row_data):
                destination_sheet.cell(row=start_row_dest + i, column=j + 1, value=cell.value)

        destination_wb.save(destination_file)
        print(f"Data successfully copied from '{source_file}' to '{destination_file}'.")

        final_wb_check = openpyxl.load_workbook(destination_file)
        final_sheet_check = final_wb_check[destination_sheet_name]
        final_row_count = final_sheet_check.max_row

        print(f"The '{destination_sheet_name}' sheet now has {final_row_count} rows (including headers).")

        if final_row_count == 376:
            print("Verification successful: The 'Raw_data' sheet has 376 rows as expected.\n")
            transfer_successful = True
        elif final_row_count > 1 and source_sheet.max_row == (final_row_count - (start_row_dest - 1)):
             print(f"Verification: The 'Raw_data' sheet has {final_row_count} rows. This means {source_sheet.max_row} data rows were copied.")
             print("This matches the expected 375 data rows plus 1 header row if 'ET.xlsx' had 375 rows.\n")
             transfer_successful = True
        else:
            print(f"Verification issue: The 'Raw_data' sheet has {final_row_count} rows.")
            print(f"Source 'ET.xlsx' had {source_sheet.max_row} rows.\n")

    except FileNotFoundError:
        print(f"Error: The source file '{source_file}' was not found.\n")
    except KeyError as e:
        print(f"Error: Sheet name issue. {e}. Please check sheet names.\n")
    except Exception as e:
        print(f"An unexpected error occurred during transfer: {e}\n")

    return transfer_successful

# ==========================================
# STEP 5: Cleanup Intermediate Files
# ==========================================
def cleanup_intermediate_files(file_list):
    print("--- Step 5: Cleaning up intermediate files ---")
    for file_path in file_list:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"Successfully deleted: '{file_path}'")
            else:
                print(f"File not found for deletion (already removed?): '{file_path}'")
        except PermissionError:
            print(f"Error: Permission denied to delete '{file_path}'. Ensure the file is not open in another program.")
        except Exception as e:
            print(f"Error deleting '{file_path}': {e}")
    print("\n")


# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    # Settings
    mpg_out = "mpg.out"
    elcoup = "mpg-ET_BL1-2-1_0.elcoup"
    txt_file = "ET.txt"
    source_excel = "ET.xlsx"
    target_excel = "rate_constant.xlsx"

    start_idx = 700
    end_idx = 1074
    match_val = "357"

    # Execute all steps in order
    print("Starting automated data processing workflow...\n" + "="*50)
    
    # 1. Extract block 2 energy and elcoup data
    extract_and_combine_data(start_idx, end_idx, match_val, mpg_out_file=mpg_out, elcoup_file=elcoup, output_file=txt_file)
    
    # 2. Convert text data to temporary Excel file
    convert_txt_to_excel(input_filepath=txt_file, output_filepath=source_excel)
    
    # 3. Find block 1 energy value and save to the 'Constants' sheet
    extract_and_save_constant(source_filename=mpg_out, target_excel=target_excel, sheet_name="Constants", cell_ref="B1")
    
    # 4. Transfer the bulk data to the 'Raw_data' sheet
    is_transfer_verified = transfer_excel_data(source_file=source_excel, destination_file=target_excel)

    # 5. Cleanup intermediate files (only if verification passes)
    if is_transfer_verified:
        cleanup_intermediate_files([txt_file, source_excel])
    else:
        print("--- Step 5 Skipped ---")
        print("Cleanup aborted because the data transfer in Step 4 could not be verified.")

    print("="*50 + "\nWorkflow complete.")