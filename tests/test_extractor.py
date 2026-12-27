"""Exercise the real page combiner with synthetic Markdown and files."""

from pathlib import Path
import tempfile
import unittest

from scan_to_epub.extractor import ExtractionResult, combine_pages


class TestCombinePages(unittest.TestCase):
    def test_separates_successful_pages_in_input_order(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            images = [output / '001.png', output / '002.png', output / '003.png']
            results = [
                ExtractionResult('003.png', 'Next page paragraph.', None),
                ExtractionResult('002.png', None, 'OCR failed'),
                ExtractionResult('001.png', '# Chapter heading', None),
            ]
            path = combine_pages(results, images, output)
            self.assertEqual(path.read_text(encoding='utf-8'),
                '<!-- Source: 001.png -->\n\n# Chapter heading\n\n---\n\n'
                '<!-- Source: 003.png -->\n\nNext page paragraph.')

    def test_comment_cannot_be_closed_by_filename(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            image = output / 'part--2.png'
            result = ExtractionResult(image.name, 'Text.', None)
            text = combine_pages([result], [image], output).read_text(encoding='utf-8')
            self.assertEqual(text, '<!-- Source: part-&#45;2.png -->\n\nText.')

    def test_no_successful_pages_yields_empty_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            image = output / '001.png'
            result = ExtractionResult(image.name, None, 'Failed')
            self.assertEqual(combine_pages([result], [image], output).read_text(encoding='utf-8'), '')


if __name__ == '__main__':
    unittest.main()
