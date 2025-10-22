import os
import shutil
from gencontent import generate_pages_recursive

def main():
    print("main starting")
    if os.path.exists("./public"):
        shutil.rmtree("./public")
    os.makedirs("./public", exist_ok=True)
    file_copyer("./static", "./public")
    generate_pages_recursive("content", "template.html", "public")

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