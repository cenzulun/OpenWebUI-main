"""
File Parser Utility for Open WebUI
Extracts readable text from various file formats (DOCX, XLSX, CSV, TXT, etc.)
"""
import io
import zipfile
import xml.etree.ElementTree as ET
import csv
import logging

log = logging.getLogger(__name__)


def parse_docx(file_content: bytes) -> str:
    """Parse Word (.docx) files and extract text"""
    try:
        # DOCX is a ZIP file containing XML
        with zipfile.ZipFile(io.BytesIO(file_content)) as zip_file:
            # Read the main document XML
            xml_content = zip_file.read('word/document.xml')

            # Parse XML
            root = ET.fromstring(xml_content)

            # Extract text from all text nodes
            text_content = []

            # Find all paragraph elements
            for para in root.iter():
                if para.tag.endswith('}p'):  # Paragraph elements
                    para_text = []
                    for text_elem in para.iter():
                        if text_elem.tag.endswith('}t'):  # Text elements
                            if text_elem.text:
                                para_text.append(text_elem.text)
                    if para_text:
                        text_content.append(''.join(para_text))

            return '\n'.join(text_content)
    except Exception as e:
        log.error(f"Error parsing DOCX file: {e}")
        return f"[Error parsing DOCX: {str(e)}]"


def parse_xlsx(file_content: bytes) -> str:
    """Parse Excel (.xlsx) files and extract text"""
    try:
        # Try to use openpyxl if available (more reliable)
        try:
            import openpyxl
            wb = openpyxl.load_workbook(io.BytesIO(file_content), read_only=True, data_only=True)
            rows_data = []

            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    row_values = []
                    for cell in row:
                        if cell is not None:
                            row_values.append(str(cell))
                        else:
                            row_values.append('')
                    if any(row_values):  # Skip completely empty rows
                        rows_data.append(','.join(row_values))

            wb.close()
            result = '\n'.join(rows_data)
            log.info(f"Parsed XLSX using openpyxl, extracted {len(result)} characters")
            return result
        except ImportError:
            log.info("openpyxl not available, using manual XML parsing")

        # Fallback to manual XML parsing
        with zipfile.ZipFile(io.BytesIO(file_content)) as zip_file:
            # First get shared strings (text values are stored separately)
            shared_strings = []
            try:
                ss_content = zip_file.read('xl/sharedStrings.xml')
                if ss_content and len(ss_content) > 0:
                    ss_root = ET.fromstring(ss_content)
                    for si in ss_root.iter():
                        if si.tag.endswith('}t'):
                            shared_strings.append(si.text or '')
                        elif si.tag.endswith('}si'):
                            # Handle structured string items
                            si_text = []
                            for t in si.iter():
                                if t.tag.endswith('}t') and t.text:
                                    si_text.append(t.text)
                            if si_text:
                                shared_strings.append(''.join(si_text))
            except (KeyError, ET.ParseError) as e:
                log.warning(f"No shared strings or parse error: {e}")

            # Find all sheet files
            sheet_files = [name for name in zip_file.namelist()
                          if name.startswith('xl/worksheets/sheet') and name.endswith('.xml')]

            if not sheet_files:
                return "[No worksheets found in Excel file]"

            rows_data = []

            for sheet_file in sorted(sheet_files):
                try:
                    sheet_content = zip_file.read(sheet_file)
                    sheet_root = ET.fromstring(sheet_content)

                    # Find all row elements
                    for row in sheet_root.iter():
                        if row.tag.endswith('}row'):
                            row_values = []
                            for cell in row.iter():
                                if cell.tag.endswith('}c'):
                                    cell_value = ''
                                    cell_type = cell.get('t', '')

                                    # Find value element
                                    for v in cell.iter():
                                        if v.tag.endswith('}v'):
                                            if cell_type == 's' and v.text:
                                                # Shared string reference
                                                try:
                                                    idx = int(v.text)
                                                    if idx < len(shared_strings):
                                                        cell_value = shared_strings[idx]
                                                    else:
                                                        cell_value = v.text
                                                except (ValueError, IndexError):
                                                    cell_value = v.text or ''
                                            elif cell_type == 'inlineStr':
                                                # Inline string
                                                for is_elem in cell.iter():
                                                    if is_elem.tag.endswith('}t'):
                                                        cell_value = is_elem.text or ''
                                                        break
                                            else:
                                                cell_value = v.text or ''
                                            break
                                        elif v.tag.endswith('}is'):
                                            # Inline string container
                                            for t in v.iter():
                                                if t.tag.endswith('}t') and t.text:
                                                    cell_value = t.text
                                                    break

                                    row_values.append(cell_value)

                            if row_values and any(row_values):
                                rows_data.append(','.join(row_values))
                except Exception as sheet_error:
                    log.warning(f"Error parsing sheet {sheet_file}: {sheet_error}")

            return '\n'.join(rows_data)
    except Exception as e:
        log.error(f"Error parsing XLSX file: {e}")
        return f"[Error parsing XLSX: {str(e)}]"


def parse_csv(file_content: bytes) -> str:
    """Parse CSV files and return as text"""
    try:
        # Try different encodings
        for encoding in ['utf-8', 'gbk', 'gb2312', 'latin-1']:
            try:
                text = file_content.decode(encoding)
                return text
            except UnicodeDecodeError:
                continue

        # Fallback
        return file_content.decode('utf-8', errors='ignore')
    except Exception as e:
        log.error(f"Error parsing CSV file: {e}")
        return f"[Error parsing CSV: {str(e)}]"


def parse_txt(file_content: bytes) -> str:
    """Parse plain text files"""
    try:
        # Try different encodings
        for encoding in ['utf-8', 'gbk', 'gb2312', 'latin-1']:
            try:
                return file_content.decode(encoding)
            except UnicodeDecodeError:
                continue

        # Fallback with ignore
        return file_content.decode('utf-8', errors='ignore')
    except Exception as e:
        log.error(f"Error parsing TXT file: {e}")
        return f"[Error parsing TXT: {str(e)}]"


def parse_file(file_content: bytes, filename: str, content_type: str = None) -> str:
    """
    Parse file based on extension or content type and return text content

    Args:
        file_content: Raw binary content of the file
        filename: Original filename
        content_type: MIME content type (optional)

    Returns:
        Extracted text content
    """
    if not file_content:
        return ""

    filename_lower = filename.lower() if filename else ""
    content_type = content_type or ""

    log.info(f"Parsing file: {filename}, type: {content_type}, size: {len(file_content)}")

    # Determine file type and parse
    if (content_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        or filename_lower.endswith('.docx')):
        result = parse_docx(file_content)
        log.info(f"Parsed DOCX, extracted {len(result)} characters")
        return result

    elif (content_type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
          or filename_lower.endswith('.xlsx')):
        result = parse_xlsx(file_content)
        log.info(f"Parsed XLSX, extracted {len(result)} characters")
        return result

    elif content_type == 'text/csv' or filename_lower.endswith('.csv'):
        result = parse_csv(file_content)
        log.info(f"Parsed CSV, extracted {len(result)} characters")
        return result

    elif (content_type and content_type.startswith('text/')) or filename_lower.endswith('.txt'):
        result = parse_txt(file_content)
        log.info(f"Parsed TXT, extracted {len(result)} characters")
        return result

    else:
        # For unknown types, try to decode as text
        log.info(f"Unknown file type, attempting text decode")
        result = parse_txt(file_content)
        return result
