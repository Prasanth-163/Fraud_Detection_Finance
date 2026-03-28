import os
import sys
import importlib.util

def check_file(file_path):
    if not file_path.endswith('.py'):
        return True
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            compile(f.read(), file_path, 'exec')
        return True
    except Exception as e:
        print(f"Syntax Error in {file_path}: {e}")
        return False

def check_imports(file_path, base_dir):
    # This is a bit more complex, but we can try to import modules
    # Skip for now and focus on syntax and structure
    pass

backend_dir = "fraud-detection/backend"
all_passed = True

for root, dirs, files in os.walk(backend_dir):
    if '.venv' in root or '__pycache__' in root:
        continue
    for file in files:
        if file.endswith('.py'):
            path = os.path.join(root, file)
            if not check_file(path):
                all_passed = False

if all_passed:
    print("All backend python files passed syntax check.")
else:
    print("Some backend files have syntax errors.")
    sys.exit(1)
