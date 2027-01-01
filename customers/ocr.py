from PIL import Image
import pytesseract
import re

def extract_text(image_path):
    with Image.open(image_path) as image:
        text = pytesseract.image_to_string(image)
    return text

def extract_details(text):
    name = None
    dob = None
    lines = text.splitlines()
    for line in lines:
        if 'Name:' in line:
            name = line.split('Name:', 1)[1].strip()
    pattern = r'\d{2}[/-]\d{2}[/-]\d{4}'
    match = re.search(pattern, text)
    if match:
        dob = match.group()
    return {
        "name": name,
        "dob": dob
    }