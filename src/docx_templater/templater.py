import zipfile
import re
import os
from xml.etree import ElementTree as ET
from io import BytesIO
from typing import Dict, Set, Tuple, List, Any, Optional


class DocxTemplater:
    def __init__(self, docx_path: str) -> None:
        self.docx_path = docx_path
        self.zip_buffer = BytesIO()
        self.patterns = [
            r'\{\{\s*([^}]+?)\s*\}\}',
            r'(?<!\{)\{\s*([^{}]+?)\s*\}(?!\})'
        ]

    def process_template(self, replacements: Dict[str, Any]) -> Tuple[bytes, Set[str]]:
        with zipfile.ZipFile(self.docx_path, 'r') as docx_zip:
            with zipfile.ZipFile(self.zip_buffer, 'w', zipfile.ZIP_DEFLATED) as output_zip:
                xml_content = None
                original_xml_content = None
                for item in docx_zip.infolist():
                    data = docx_zip.read(item.filename)

                    if item.filename == 'word/document.xml':
                        original_xml_content = data.decode('utf-8')
                        xml_content = self._process_xml_content(
                            original_xml_content, replacements)
                        data = xml_content.encode('utf-8')

                    output_zip.writestr(item, data)

        variables = self._get_variables(
            original_xml_content) if original_xml_content else set()
        return self.zip_buffer.getvalue(), variables

    def _get_variables(self, xml_content: str) -> Set[str]:
        variables = set()
        root = ET.fromstring(xml_content)
        paragraphs = root.findall(
            './/w:p', {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})

        for para in paragraphs:
            para_text = "".join(
                t.text or "" for t in para.findall('.//w:t', {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}))

            for pattern in self.patterns:
                matches = re.finditer(pattern, para_text)
                for match in matches:
                    variables.add(match.group(1).strip())

        return variables

    def _process_xml_content(self, xml_content: str, replacements: Dict[str, Any]) -> str:
        root = ET.fromstring(xml_content)
        paragraphs = root.findall(
            './/w:p', {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})

        for para in paragraphs:
            self._merge_and_replace_in_paragraph(para, replacements)

        return ET.tostring(root, encoding='unicode')

    def _merge_and_replace_in_paragraph(self, paragraph: ET.Element, replacements: Dict[str, Any]) -> None:
        runs = paragraph.findall(
            './/w:r', {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})

        if not runs:
            return

        full_text = ""
        text_positions = []

        for i, run in enumerate(runs):
            text_elem = run.find(
                './/w:t', {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'})
            if text_elem is not None:
                start_pos = len(full_text)
                run_text = text_elem.text or ""
                full_text += run_text
                text_positions.append({
                    'run_index': i,
                    'run': run,
                    'text_elem': text_elem,
                    'start': start_pos,
                    'end': start_pos + len(run_text),
                    'original_text': run_text
                })

        for pattern in self.patterns:
            matches = list(re.finditer(pattern, full_text))

            for match in reversed(matches):
                tag_name = match.group(1).strip()
                start_pos = match.start()
                end_pos = match.end()

                if tag_name in replacements:
                    replacement_value = replacements[tag_name]
                    replacement_text = str(
                        replacement_value) if replacement_value is not None and replacement_value != "" else ""
                else:
                    replacement_text = ""

                self._replace_text_across_runs(
                    text_positions, start_pos, end_pos,
                    replacement_text, paragraph, runs
                )

                self._update_positions_after_replacement(
                    text_positions, start_pos, end_pos, replacement_text
                )

    def _update_positions_after_replacement(self, text_positions: List[Dict[str, Any]], start_pos: int, end_pos: int, replacement_text: str) -> None:
        length_diff = len(replacement_text) - (end_pos - start_pos)

        for pos_info in text_positions:
            if pos_info['start'] >= end_pos:
                pos_info['start'] += length_diff
                pos_info['end'] += length_diff

    def _replace_text_across_runs(self, text_positions: List[Dict[str, Any]], start_pos: int, end_pos: int, replacement_text: str, paragraph: ET.Element, runs: List[ET.Element]) -> None:
        affected_runs = []

        for pos_info in text_positions:
            if pos_info['end'] > start_pos and pos_info['start'] < end_pos:
                affected_runs.append(pos_info)

        if not affected_runs:
            return

        first_run = affected_runs[0]
        relative_start = max(0, start_pos - first_run['start'])
        original_text = first_run['text_elem'].text or ""

        if len(affected_runs) == 1:
            relative_end = min(len(original_text),
                               end_pos - first_run['start'])
            new_text = (original_text[:relative_start] +
                        replacement_text +
                        original_text[relative_end:])
            first_run['text_elem'].text = new_text
            first_run['original_text'] = new_text
        else:
            new_text = original_text[:relative_start] + replacement_text
            first_run['text_elem'].text = new_text
            first_run['original_text'] = new_text

            for run_info in affected_runs[1:-1]:
                run_info['text_elem'].text = ""
                run_info['original_text'] = ""

            if len(affected_runs) > 1:
                last_run = affected_runs[-1]
                relative_end = end_pos - last_run['start']
                last_original = last_run['text_elem'].text or ""
                if relative_end < len(last_original):
                    new_last_text = last_original[relative_end:]
                    last_run['text_elem'].text = new_last_text
                    last_run['original_text'] = new_last_text
                else:
                    last_run['text_elem'].text = ""
                    last_run['original_text'] = ""


def template_docx(input_path: str, output_path: str, replacements: Dict[str, Any]) -> Set[str]:
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    templater = DocxTemplater(input_path)
    result, variables = templater.process_template(replacements)

    with open(output_path, 'wb') as f:
        f.write(result)

    return variables
