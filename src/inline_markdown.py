import re
from enum import Enum

from textnode import TextNode, TextType, text_node_to_html_node
from htmlnode import HTMLNode, LeafNode, ParentNode

class BlockType(Enum):
    
    PARAGRAPH = 'paragraph'
    HEADING = 'heading'
    CODE = 'code'
    QUOTE = 'quote'
    UNORDERED_LIST = 'unordered_list'
    ORDERED_LIST = 'ordered_list'


def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        split_nodes = []
        sections = old_node.text.split(delimiter)
        if len(sections) % 2 == 0:
            raise ValueError("invalid markdown, formatted section not closed")
        for i in range(len(sections)):
            if sections[i] == "":
                continue
            if i % 2 == 0:
                split_nodes.append(TextNode(sections[i], TextType.TEXT))
            else:
                split_nodes.append(TextNode(sections[i], text_type))
        new_nodes.extend(split_nodes)
    return new_nodes


def split_nodes_image(old_nodes):
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        original_text = old_node.text
        images = extract_markdown_images(original_text)
        if len(images) == 0:
            new_nodes.append(old_node)
            continue
        for image in images:
            sections = original_text.split(f"![{image[0]}]({image[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, image section not closed")
            if sections[0] != "":
                new_nodes.append(TextNode(sections[0], TextType.TEXT))
            new_nodes.append(
                TextNode(
                    image[0],
                    TextType.IMAGE,
                    image[1],
                )
            )
            original_text = sections[1]
        if original_text != "":
            new_nodes.append(TextNode(original_text, TextType.TEXT))
    return new_nodes


def split_nodes_link(old_nodes):
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        original_text = old_node.text
        links = extract_markdown_links(original_text)
        if len(links) == 0:
            new_nodes.append(old_node)
            continue
        for link in links:
            sections = original_text.split(f"[{link[0]}]({link[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, link section not closed")
            if sections[0] != "":
                new_nodes.append(TextNode(sections[0], TextType.TEXT))
            new_nodes.append(TextNode(link[0], TextType.LINK, link[1]))
            original_text = sections[1]
        if original_text != "":
            new_nodes.append(TextNode(original_text, TextType.TEXT))
    return new_nodes


def extract_markdown_images(text):
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    return matches


def extract_markdown_links(text):
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    return matches

def text_to_textnodes(text):
    node_list = [TextNode(text, TextType.TEXT)]
    node_list = split_nodes_delimiter(node_list, '**', TextType.BOLD)
    node_list = split_nodes_delimiter(node_list, '_', TextType.ITALIC)
    node_list = split_nodes_delimiter(node_list, '`', TextType.CODE)
    node_list = split_nodes_image(node_list)
    node_list = split_nodes_link(node_list)
    return node_list

def markdown_to_blocks(markdown):
    block_list = markdown.split('\n\n')
    for block in range(len(block_list)):
        if block_list[block] == None:
            del block_list[block]
        block_list[block] = block_list[block].strip()
    return block_list

def block_to_block_type(text):
    if text.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
        return BlockType.HEADING
    if text.startswith("```") and text.endswith("```"):
        return BlockType.CODE
    if text.startswith(">"):
        return BlockType.QUOTE
    if text.startswith("- "):
        return BlockType.UNORDERED_LIST
    if text.startswith("1. "):
        return BlockType.ORDERED_LIST
    else:
        return BlockType.PARAGRAPH

def text_to_children(text):
    html_node_list = []
    text_node_list = text_to_textnodes(text)
    for text_node in text_node_list:
        html_node_list.append(text_node_to_html_node(text_node))
    return html_node_list

def heading_counter(text):
    counter = 0
    char_list = list(text)
    for char in char_list:
        if char == "#":
            counter += 1
        if char != "#":
            break
    if counter > 6:
        counter = 6
    return counter

def prefix_counter(text):
    counter = 0
    char_list = list(text)
    for char in char_list:
        if char == " ":
            break
        counter += 1
    return counter + 1
    
def markdown_to_html_node(markdown):
    nodes = []
    blocks = markdown_to_blocks(markdown)
    for block in blocks:
        current_type = block_to_block_type(block)
        if current_type == BlockType.QUOTE:
            lines = block.splitlines()  
            cleaned = []
            for line in lines:
                s = line.lstrip()
                if s.startswith(">"):
                    s = s[1:]
                    if s.startswith(" "):
                        s = s[1:]
                s = s.strip()
                if s:
                    cleaned.append(s)
            content = " ".join(cleaned)
            nodes.append(ParentNode("blockquote", text_to_children(content)))
        if current_type == BlockType.UNORDERED_LIST:
            block_list = block.split("\n")
            children = []
            for li_block in block_list:
                trimmed_block = li_block[2:]
                child_node = ParentNode("li", text_to_children(trimmed_block))
                children.append(child_node)
            nodes.append(ParentNode("ul", children))
        if current_type == BlockType.ORDERED_LIST:
            block_list = block.split("\n")
            children = []
            for li_block in block_list:
                counter = prefix_counter(li_block)
                trimmed_block = li_block[counter:]
                child_node = ParentNode("li", text_to_children(trimmed_block))
                children.append(child_node)
            nodes.append(ParentNode("ol", children))
        if current_type == BlockType.CODE:
            trimmed_block = block.lstrip("`\n")
            trimmed_block = trimmed_block.rstrip("`")
            text_node = TextNode(trimmed_block, TextType.CODE)
            nodes.append(ParentNode("pre", [text_node_to_html_node(text_node)]))
        if current_type == BlockType.HEADING:
            counter = heading_counter(block)
            trimmed_block = block[counter + 1:]
            nodes.append(ParentNode(f"h{counter}", text_to_children(trimmed_block)))
        if current_type == BlockType.PARAGRAPH:
            trimmed_block = block.replace("\n", " ")
            if trimmed_block != "":
                nodes.append(ParentNode("p", text_to_children(trimmed_block)))
    return ParentNode("div", nodes)

