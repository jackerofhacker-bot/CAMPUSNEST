import os
import re
import zlib
import zipfile

def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """
    Extract text content from PDF binary data without external dependencies.
    Decodes FlateDecode streams and extracts text strings from PDF content streams.
    """
    extracted_text_chunks = []
    
    # 1. Try to find and decode all stream ... endstream blocks
    stream_pattern = re.compile(b'stream[\r\n]+(.*?)[\r\n]+endstream', re.DOTALL)
    
    for match in stream_pattern.finditer(pdf_bytes):
        raw_stream = match.group(1)
        decompressed = None
        
        # Try decompressing with zlib (FlateDecode)
        try:
            decompressed = zlib.decompress(raw_stream)
        except Exception:
            # Try raw zlib without header
            try:
                decompressed = zlib.decompress(raw_stream, -15)
            except Exception:
                decompressed = raw_stream
                
        if decompressed:
            try:
                # Look for PDF text show operators: (text) Tj, 'text' ', "text" ", or [(t)(e)(x)(t)] TJ
                # Extract strings inside parentheses followed by Tj or inside TJ arrays
                tj_matches = re.findall(rb'\((.*?)\)\s*T[jJ]', decompressed)
                for tm in tj_matches:
                    clean = tm.decode('latin1', errors='ignore')
                    # Unescape standard PDF escapes
                    clean = clean.replace('\\n', '\n').replace('\\r', '\r').replace('\\t', '\t').replace('\\(', '(').replace('\\)', ')')
                    if clean.strip():
                        extracted_text_chunks.append(clean)
                
                # Also check array TJ patterns: [(str) 10 (str2)] TJ
                array_tj = re.findall(rb'\[(.*?)\]\s*TJ', decompressed, re.DOTALL)
                for at in array_tj:
                    parts = re.findall(rb'\((.*?)\)', at)
                    line_parts = []
                    for p in parts:
                        clean = p.decode('latin1', errors='ignore')
                        clean = clean.replace('\\n', '\n').replace('\\r', '\r').replace('\\t', '\t').replace('\\(', '(').replace('\\)', ')')
                        line_parts.append(clean)
                    if line_parts:
                        extracted_text_chunks.append("".join(line_parts))
            except Exception:
                pass
                
    if extracted_text_chunks:
        full_text = "\n".join(extracted_text_chunks)
        # Clean up repetitive whitespaces
        full_text = re.sub(r'[ \t]+', ' ', full_text)
        return full_text.strip()
        
    # Fallback: scan for any readable text inside the PDF file
    try:
        raw_strings = re.findall(rb'\(([a-zA-Z0-9\s.,!?:;_\-/\'\"]{3,})\)', pdf_bytes)
        if raw_strings:
            return "\n".join(s.decode('latin1', errors='ignore') for s in raw_strings)
    except Exception:
        pass
        
    return ""

def extract_text_from_file(file_path: str) -> str:
    """
    Extract readable text from PDF, DOCX, TXT, or MD files.
    """
    if not os.path.exists(file_path):
        return ""
        
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.pdf':
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            text = extract_text_from_pdf_bytes(data)
            if text:
                return text
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
            
    elif ext in ['.txt', '.md', '.py', '.json', '.csv']:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception:
            pass
            
    elif ext == '.docx':
        try:
            with zipfile.ZipFile(file_path) as docx:
                xml_content = docx.read('word/document.xml').decode('utf-8')
                text = re.sub(r'<[^>]+>', ' ', xml_content)
                text = re.sub(r'\s+', ' ', text)
                return text.strip()
        except Exception as e:
            print(f"Error extracting DOCX text: {e}")
            
    # Default fallback
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception:
        return ""

