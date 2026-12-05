import docx2txt

def read_docx_text(file_path):
    text = docx2txt.process(file_path)
    return text.strip()
