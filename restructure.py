import os
import shutil

base_dir = r"c:\Projects\CN_Intern\CN-Major-Project-3"

folders_to_create = [
    "config",
    "config/settings",
    "apps",
    "apps/books",
    "apps/cart",
    "apps/users",
    "apps/newsletter",
    "apps/ai_summary",
    "apps/core",
    "templates",
    "templates/base",
    "templates/components",
    "templates/books",
    "templates/cart",
    "templates/dashboard",
    "static",
    "static/css",
    "static/js",
    "static/images",
    "static/animations",
    "media"
]

for folder in folders_to_create:
    os.makedirs(os.path.join(base_dir, folder), exist_ok=True)

# Create __init__.py files
init_folders = [
    "config", "config/settings", "apps", 
    "apps/books", "apps/cart", "apps/users", 
    "apps/newsletter", "apps/ai_summary", "apps/core"
]

for folder in init_folders:
    open(os.path.join(base_dir, folder, "__init__.py"), 'a').close()

print("Directories created successfully.")
