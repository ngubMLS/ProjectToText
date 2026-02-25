import os
import shutil

def list_tree(startpath):
    for root, dirs, files in os.walk(startpath):
        rel_path = os.path.relpath(root, startpath)
        if rel_path == '.':
            level = 0
        else:
            level = rel_path.count(os.sep) + 1
        indent = ' ' * 4 * (level)
        print(f'{indent}{os.path.basename(root)}/')
        subindent = ' ' * 4 * (level + 1)
        for f in files:
            print(f'{subindent}{f}')

def convert_extensions_to_txt(target_directory):
    history = {'renames': {}, 'flattened_dir': None}
    flattened_dir = os.path.join(target_directory, "directory flattened")
    
    if not os.path.exists(flattened_dir):
        os.makedirs(flattened_dir)
    history['flattened_dir'] = flattened_dir
    
    for root, dirs, files in os.walk(target_directory):
        # Prevent recursion into the flattened directory
        if "directory flattened" in dirs:
            dirs.remove("directory flattened")
            
        for file in files:
            old_filepath = os.path.join(root, file)
            base_name, extension = os.path.splitext(file)
            full_base_path = os.path.join(root, base_name)
            
            if extension.lower() == '.txt':
                # Copy existing .txt files to the flattened directory as well
                dest_path = os.path.join(flattened_dir, file)
                counter = 1
                while os.path.exists(dest_path):
                    dest_path = os.path.join(flattened_dir, f"{base_name}_{counter}.txt")
                    counter += 1
                shutil.copy2(old_filepath, dest_path)
                continue
                
            new_filepath = f"{full_base_path}.txt"
            
            # Ensure unique filename for the in-place rename
            counter = 1
            while os.path.exists(new_filepath):
                new_filepath = f"{full_base_path}_{counter}.txt"
                counter += 1

            os.rename(old_filepath, new_filepath)
            history['renames'][new_filepath] = old_filepath
            
            # Copy the newly converted file to the flattened directory
            dest_filename = os.path.basename(new_filepath)
            dest_path = os.path.join(flattened_dir, dest_filename)
            
            # Collision check in flattened directory
            counter = 1
            f_name, f_ext = os.path.splitext(dest_filename)
            while os.path.exists(dest_path):
                dest_path = os.path.join(flattened_dir, f"{f_name}_{counter}{f_ext}")
                counter += 1
            shutil.copy2(new_filepath, dest_path)
            
    return history

def revert_changes(history):
    # Undo the in-place renames
    for new_path, old_path in history['renames'].items():
        if os.path.exists(new_path):
            os.rename(new_path, old_path)
            
    # Remove the flattened directory and its contents
    if history['flattened_dir'] and os.path.exists(history['flattened_dir']):
        shutil.rmtree(history['flattened_dir'])
        
    print("Revert complete (files renamed back and flattened directory removed).")

def main():
    while True:
        target_dir = input("Enter the directory path: ").strip().strip('"').strip("'")
        
        if not os.path.isdir(target_dir):
            print(f"Error: '{target_dir}' is not a valid directory.")
            continue
        
        print("\n--- File Tree Preview ---")
        list_tree(target_dir)
        print("-------------------------\n")
        
        confirm = input(f"Proceed with converting files in '{target_dir}' to .txt? (y/n): ").lower()
        if confirm != 'y':
            print("Operation cancelled.")
            continue

        history = convert_extensions_to_txt(target_dir)
        print(f"Successfully converted {len(history)} files.")
        
        action = input("Type 'REVERT' to undo changes, or press Enter to finish: ").strip().upper()
        if action == 'REVERT':
            revert_changes(history)
        
        break

if __name__ == "__main__":
    main()
