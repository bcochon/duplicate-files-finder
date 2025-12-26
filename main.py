from os import listdir, path;
import hashlib


def get_file_hash(file_path):
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def merge_dicts(dict1, dict2):
    for key, value in dict2.items():
        if key in dict1:
            dict1[key].append(value)
        else:
            dict1[key] = [value]
    return dict1

def get_files_recursive(dir_path, tab: str = "  "):
    print(f"\n{dir_path}\n", end="")
    files_in_dir = 0
    files = {}
    try:
        for item in listdir(dir_path):
            item_path = path.join(dir_path, item)
            if path.isdir(item_path):
                new_files = get_files_recursive(item_path, tab + "  ")
                files = merge_dicts(files, new_files)
            else:
                files_in_dir += 1
                print(f"\r{tab}Processed: {files_in_dir:04d} | Processing: {item}", end="")
                files = merge_dicts(files, {get_file_hash(item_path): item_path})
    except PermissionError:
        files["error"] = "Permission Denied"
    return files

def get_duplicates(dir_path):
    dir_tree = get_files_recursive(dir_path)
    duplicates = {hash_value: paths for hash_value, paths in dir_tree.items() if len(paths) > 1}
    return duplicates

def delete_files(file_paths):
    for file_path in file_paths:
        try:
            path.remove(file_path)
            print(f"Deleted: {file_path}")
        except Exception as e:
            print(f"Error deleting {file_path}: {e}")

def delete_duplicates(duplicates):
    for hash_value, paths in duplicates.items():
        print(f"\nDuplicate files for hash {hash_value}:")
        for i, p in enumerate(paths):
            print(f"  [{i}] {p}")
        to_delete = input("Enter the indices of files to delete (comma-separated), or 'all' to delete all but one: ")
        if to_delete.lower() == 'all':
            delete_files(paths[1:])
        else:
            indices = [int(idx.strip()) for idx in to_delete.split(",") if idx.strip().isdigit()]
            files_to_delete = [paths[i] for i in indices if 0 <= i < len(paths)]
            delete_files(files_to_delete)

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python main.py <directory_path>")
        sys.exit(1)
    
    directory_path = sys.argv[1]
    if not path.exists(directory_path):
        print(f"Error: The path '{directory_path}' does not exist.")
        sys.exit(1)
    
    duplicates = get_duplicates(directory_path)
    delete_duplicates(duplicates)