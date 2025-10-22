import os
import shutil
import sys
from gencontent import generate_pages_recursive

def main():

    base_path = "/"
    if len(sys.argv) >= 2:
        base_path = sys.argv[1]

    print("main starting")
    if os.path.exists("./docs"):
        shutil.rmtree("./docs")
    os.makedirs("./docs", exist_ok=True)
    file_copyer("./static", "./docs")
    generate_pages_recursive("content", "template.html", "docs", base_path)
    

def file_copyer(src, dst):
    for name in os.listdir(src):
        src_path = os.path.join(src, name)
        dst_path = os.path.join(dst, name)
        if os.path.isfile(src_path):
            shutil.copy(src_path, dst_path)
            print(f"Copying {src_path} -> {dst_path}")
        else:
            os.makedirs(dst_path, exist_ok=True)
            file_copyer(src_path, dst_path)

main()