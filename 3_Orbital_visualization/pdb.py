import sys
import os

def process_structures(pdb_file, xyz_file, num_protein_atoms, pdb_output_file, remaining_xyz_output_file):
    """
    Reads coordinates for the first N atoms from an XYZ file.
    Replaces the coordinates in the first N ATOM/HETATM records of a PDB file.
    Comments out the first line of the output PDB by prepending '# '.
    Extracts the remaining atoms from the XYZ file into a new XYZ file.

    Args:
        pdb_file (str): Path to the input PDB file (topology reference).
        xyz_file (str): Path to the input XYZ file (contains new coordinates).
        num_protein_atoms (int): The number of protein atoms in the XYZ file
                                 whose coordinates should be used for the PDB.
        pdb_output_file (str): Path for the output PDB file (updated coordinates).
        remaining_xyz_output_file (str): Path for the output XYZ file
                                         (remaining atoms).
    """
    xyz_coords = []
    remaining_xyz_lines = []
    comment_line = "" # To store the comment line from the XYZ file

    # --- Read coordinates and remaining lines from the XYZ file ---
    try:
        with open(xyz_file, 'r') as f_xyz:
            # XYZ format:
            # Line 1: Number of atoms (total)
            # Line 2: Comment/title
            # Subsequent lines: Element X Y Z

            # Read header
            try:
                total_xyz_atoms_str = f_xyz.readline().strip()
                total_xyz_atoms = int(total_xyz_atoms_str)
                comment_line = f_xyz.readline().strip() # Store the comment line
            except (ValueError, IndexError):
                print(f"Error reading header from {xyz_file}. Is it a valid XYZ file?")
                return False
            except Exception as e:
                print(f"Error reading header from {xyz_file}: {e}")
                return False

            if total_xyz_atoms < num_protein_atoms:
                print(f"Warning: XYZ file contains only {total_xyz_atoms} atoms, but you requested {num_protein_atoms} for PDB update.")
                # We will still attempt to read num_protein_atoms, but only use
                # as many valid coordinate lines as are available.
                pass

            # Read the specified number of protein atom coordinates
            print(f"Reading coordinates for the first {num_protein_atoms} atoms from {xyz_file}...")
            # Read exactly the number requested, handling potential EOF
            for i in range(num_protein_atoms):
                line = f_xyz.readline()
                if not line:
                    # If file ends prematurely while reading protein atoms for PDB
                    print(f"Error: Unexpected end of XYZ file while reading protein atom {i + 1}/{num_protein_atoms} for PDB.")
                    # If we don't get enough protein atoms from XYZ, this is likely an issue.
                    # Abort for safety as xyz_coords is incomplete for the requested count.
                    return False
                parts = line.split()
                if len(parts) < 4:
                     print(f"Error: Invalid line format in {xyz_file} at line {i + 3}: '{line.strip()}'. Expected 'Element X Y Z'.")
                     return False
                try:
                    x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    xyz_coords.append((x, y, z))
                except ValueError:
                     print(f"Error: Could not parse coordinates as numbers in {xyz_file} at line {i + 3}: '{line.strip()}'.")
                     return False

            # Read the remaining lines for the second XYZ file
            print("Reading remaining lines from XYZ file...")
            for line in f_xyz:
                remaining_xyz_lines.append(line)

    except FileNotFoundError:
        print(f"Error: XYZ file not found at '{xyz_file}'")
        return False
    except Exception as e:
        print(f"An unexpected error occurred while reading {xyz_file}: {e}")
        return False

    # Check if we read the expected number of protein coordinates
    if len(xyz_coords) < num_protein_atoms:
         # This check is after the loop, so it confirms if the loop finished correctly
         # or if the file ended early (handled above).
         # This specific message is useful if the XYZ file was shorter than requested but didn't cause an EOF mid-read.
         if total_xyz_atoms >= num_protein_atoms: # If total atoms were enough, but reading failed
             print(f"Error: Expected {num_protein_atoms} protein atom coordinates from XYZ, but successfully read only {len(xyz_coords)}. Aborting.")
             return False
         elif total_xyz_atoms > 0: # If XYZ was just shorter than requested
              print(f"Warning: Expected {num_protein_atoms} protein atom coordinates from XYZ, but only {len(xyz_coords)} were available in the file. Using {len(xyz_coords)}.")


    # --- Process PDB and write updated PDB ---
    atom_index = 0 # Counter for ATOM/HETATM lines processed in PDB for replacement
    is_first_line = True # Flag for handling the first line of the PDB output

    print(f"Processing {pdb_file} and writing to {pdb_output_file}...")
    try:
        with open(pdb_file, 'r') as f_pdb, open(pdb_output_file, 'w') as f_out:
            for line in f_pdb:
                # Handle the very first line by commenting it out
                if is_first_line:
                    is_first_line = False # Turn off flag after processing the first line
                    # Prepend '#' and a space to comment out the line
                    # Using lstrip() helps if the original line had leading spaces
                    commented_line = "# " + line.lstrip()
                    f_out.write(commented_line)
                    # Use continue to skip the rest of the loop logic for the first line,
                    # as it's typically a header/remark and not an ATOM/HETATM record
                    continue

                # Process ATOM/HETATM lines for coordinate replacement
                if (line.startswith("ATOM") or line.startswith("HETATM")):
                     # Check if we still need to replace coordinates for this atom record
                     # and if we have corresponding XYZ coordinates available
                     if atom_index < num_protein_atoms and atom_index < len(xyz_coords):
                        # Extract parts before and after coordinates (using 0-indexed slicing)
                        # PDB fixed columns (approx): Name 1-6, AtID 7-11, AtName 13-16, Res 18-20, ResID 23-26 etc.
                        # Coords X 31-38, Y 39-46, Z 47-54
                        pdb_start = line[:30] # Includes record name, atom_id, name, res, etc. up to column 30
                        pdb_end = line[54:] # Includes occupancy, temp_factor, element, charge, newline from column 55 onwards

                        # Get the new coordinates from the XYZ data
                        # Use atom_index to get the Nth coordinate set from the XYZ list
                        new_x, new_y, new_z = xyz_coords[atom_index]

                        # Format the new coordinates into fixed-width strings (8 characters, 3 decimal places, right-aligned)
                        # This matches the standard PDB format for coordinates.
                        try:
                            formatted_x = f"{new_x:8.3f}"
                            formatted_y = f"{new_y:8.3f}"
                            formatted_z = f"{new_z:8.3f}"
                        except ValueError:
                            print(f"Error: Invalid coordinate value found in XYZ data for atom index {atom_index} ({new_x}, {new_y}, {new_z}). Cannot format.")
                            # Fallback: Write original PDB line for this atom if formatting fails
                            f_out.write(line)
                            print(f"Warning: Writing original PDB line for atom index {atom_index} due to formatting error.")
                            atom_index += 1 # Still count this line attempt in PDB
                            continue # Go to next line

                        # Construct the new PDB line by inserting the formatted coordinates
                        # Ensure correct spacing alignment by using the fixed-width formatters
                        new_line = f"{pdb_start}{formatted_x}{formatted_y}{formatted_z}{pdb_end}"

                        f_out.write(new_line)
                        atom_index += 1
                     else:
                         # If we've processed enough ATOM/HETATM lines for coordinate replacement,
                         # or if we ran out of XYZ coordinates to use,
                         # write the remaining ATOM/HETATM lines from PDB as is.
                         f_out.write(line)

                else:
                    # Write non-ATOM/HETATM lines as they are (TER, END, CRYST1, etc.)
                    # Note: The first line (handled by is_first_line) won't reach this else block.
                    f_out.write(line)

        # Report how many PDB atom lines were actually processed for coordinate replacement
        # This min() handles cases where PDB has fewer ATOM lines than num_protein_atoms requested
        # or where XYZ file had fewer valid coordinate lines than requested.
        print(f"Finished processing PDB. Updated coordinates for {min(atom_index, len(xyz_coords))} ATOM/HETATM records.")

    except FileNotFoundError:
        print(f"Error: PDB file not found at '{pdb_file}'")
        return False
    except Exception as e:
        print(f"An unexpected error occurred while processing {pdb_file} or writing to {pdb_output_file}: {e}")
        return False

    # --- Write remaining XYZ file ---
    num_remaining_atoms = len(remaining_xyz_lines)
    print(f"Writing remaining {num_remaining_atoms} atoms to {remaining_xyz_output_file}...")

    try:
        with open(remaining_xyz_output_file, 'w') as f_rem_xyz:
            # Write header for the remaining XYZ file
            f_rem_xyz.write(f"{num_remaining_atoms}\n")
            f_rem_xyz.write(f"{comment_line}\n") # Use the stored comment line

            # Write the collected remaining lines
            for line in remaining_xyz_lines:
                f_rem_xyz.write(line)

        print(f"Successfully created {remaining_xyz_output_file}.")
        return True # Indicate overall success

    except Exception as e:
        print(f"An unexpected error occurred while writing to {remaining_xyz_output_file}: {e}")
        return False


# --- Main execution block ---
if __name__ == "__main__":
    # Define input and output file names and the number of atoms
    pdb_input_file = "topology.pdb"
    xyz_input_file = "final.xyz"
    protein_atom_count = 246  # The specified number of protein atoms for PDB update
    pdb_output_file = "mp11.pdb" # Output PDB file (updated coordinates)
    remaining_xyz_output_file = "remaining.xyz" # Output XYZ file for remaining atoms

    # Basic input validation
    if not os.path.exists(pdb_input_file):
        print(f"Error: Input PDB file not found: {pdb_input_file}")
        sys.exit(1)

    if not os.path.exists(xyz_input_file):
        print(f"Error: Input XYZ file not found: {xyz_input_file}")
        sys.exit(1)

    if not isinstance(protein_atom_count, int) or protein_atom_count <= 0:
         print("Error: The number of protein atoms must be a positive integer for PDB update.")
         sys.exit(1)

    # Run the processing function
    success = process_structures(
        pdb_input_file,
        xyz_input_file,
        protein_atom_count,
        pdb_output_file,
        remaining_xyz_output_file
    )

    if success:
        sys.exit(0) # Indicate success
    else:
        sys.exit(1) # Indicate failure