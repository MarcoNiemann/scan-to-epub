"""Exercise CLI option resolution without invoking OCR or creating an EPUB."""

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import cli


class TestOcrOptions(unittest.TestCase):
    def invoke_cli(self, *flags):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, 'page.png').touch()
            with (
                patch.object(sys, 'argv', [
                    'scan-to-epub', directory, '--no-combine', '--no-epub', *flags
                ]),
                patch.object(cli, 'extract_pages', return_value=[]) as extract,
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                try:
                    cli.main()
                except SystemExit as exc:
                    return exc.code, extract.call_args
                return 0, extract.call_args

    def test_auto_language_without_backend(self):
        code, call = self.invoke_cli('--ocr-language', 'auto')
        self.assertEqual(code, 0)
        self.assertEqual(call.kwargs['ocr_backend'], 'auto')
        self.assertEqual(call.kwargs['ocr_languages'], 'auto')

    def test_default_still_tesseract(self):
        code, call = self.invoke_cli()
        self.assertEqual(code, 0)
        self.assertEqual(call.kwargs['ocr_backend'], 'tesseract')
        self.assertIsNone(call.kwargs['ocr_languages'])

    def test_explicit_languages_still_default_tesseract(self):
        code, call = self.invoke_cli('--ocr-language', 'de,en')
        self.assertEqual(code, 0)
        self.assertEqual(call.kwargs['ocr_backend'], 'tesseract')
        self.assertEqual(call.kwargs['ocr_languages'], ['de', 'en'])

    def test_explicit_auto_backend(self):
        code, call = self.invoke_cli('--ocr-backend', 'auto')
        self.assertEqual(code, 0)
        self.assertEqual(call.kwargs['ocr_backend'], 'auto')

    def test_explicit_incompatible_backend_is_rejected(self):
        for backend in ('tesseract', 'easyocr'):
            with self.subTest(backend=backend):
                code, call = self.invoke_cli('--ocr-backend', backend, '--ocr-language', 'auto')
                self.assertEqual(code, 2)
                self.assertIsNone(call)

    def test_auto_backend_rejects_explicit_language(self):
        code, call = self.invoke_cli('--ocr-backend', 'auto', '--ocr-language', 'de')
        self.assertEqual(code, 2)
        self.assertIsNone(call)


if __name__ == '__main__':
    unittest.main()
