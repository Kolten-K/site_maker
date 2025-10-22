import os 
from inline_markdown import markdown_to_html_node

def extract_title(markdown):
    lines = markdown.split("\n")
    for line in lines:
        s = line.lstrip()
        if s.startswith("# "):
            return s[2:].strip()
    raise Exception("Not an h1 header")


         
def generate_page(from_path, template_path, dest_path, base_path):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, "r", encoding="utf-8") as f:
        markdown = f.read()
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()
    html = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)
    page = template.replace("{{ Title }}", title).replace("{{ Content }}", html)
    page = page.replace('href="/', f'href="{base_path}')
    page = page.replace('src="/', f'src="{base_path}')
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(page)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, base_path):
    for name in os.listdir(dir_path_content):
        full_path = os.path.join(dir_path_content, name)
        if os.path.isdir(full_path):
            new_content_dir = full_path
            new_dest_dir = os.path.join(dest_dir_path, name)
            generate_pages_recursive(new_content_dir, template_path, new_dest_dir, base_path)
        elif os.path.isfile(full_path) and name.endswith(".md"):
            out_name = name.replace(".md", ".html")
            out_path = os.path.join(dest_dir_path, out_name)
            os.makedirs(dest_dir_path, exist_ok=True)
            generate_page(full_path, template_path, out_path, base_path)




