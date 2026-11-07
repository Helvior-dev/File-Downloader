"""Offline tests for filename handling and streamed downloads."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

from file_downloader import (
    download_file,
    get_filename_from_cd,
    get_filename_from_url,
    sanitize_filename,
    validate_url,
)


TEST_TEMP_DIR = Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir())) / "Temp" / "opencode"


class FakeResponse:
    def __init__(self, chunks, headers=None):
        self.chunks = chunks
        self.headers = headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, chunk_size):
        self.chunk_size = chunk_size
        for chunk in self.chunks:
            if isinstance(chunk, BaseException):
                raise chunk
            yield chunk


class FakeProgress:
    def __init__(self):
        self.updates = []

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def update(self, amount):
        self.updates.append(amount)


class FilenameTests(unittest.TestCase):
    def test_content_disposition_supports_regular_and_utf8_names(self):
        self.assertEqual(
            get_filename_from_cd("attachment; filename*=UTF-8''r%C3%A9sum%C3%A9.zip"),
            "résumé.zip",
        )
        self.assertEqual(
            get_filename_from_cd('attachment; filename="report final.zip"'),
            "report final.zip",
        )
        self.assertIsNone(get_filename_from_cd(None))

    def test_filenames_cannot_escape_download_directory_or_use_devices(self):
        self.assertEqual(sanitize_filename("../../outside.txt"), ".._.._outside.txt")
        self.assertEqual(sanitize_filename(r"C:\Windows\system.ini"), "C__Windows_system.ini")
        self.assertEqual(sanitize_filename("CON.txt"), "_CON.txt")
        self.assertEqual(sanitize_filename("...  "), "downloaded_file")

    def test_url_filename_ignores_query_and_decodes_path(self):
        self.assertEqual(get_filename_from_url("https://example.org/files/my%20file.zip?token=secret"),
                         "my file.zip")
        self.assertEqual(get_filename_from_url("https://example.org/files/"), "downloaded_file")

    def test_only_http_urls_without_embedded_credentials_are_allowed(self):
        for url in ("ftp://example.org/file", "https:///missing-host", "https://user:pass@example.org/file"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate_url(url)
        validate_url("https://example.org/file")


class DownloadTests(unittest.TestCase):
    def test_download_streams_to_safe_name_and_preserves_existing_file(self):
        with tempfile.TemporaryDirectory(dir=TEST_TEMP_DIR) as directory:
            folder = Path(directory)
            existing = folder / "report.zip"
            existing.write_bytes(b"old")
            response = FakeResponse(
                [b"abc", b"def"],
                {"Content-Length": "6", "Content-Disposition": 'attachment; filename="report.zip"'},
            )
            progress = FakeProgress()
            with patch("file_downloader.requests.get", return_value=response) as get, \
                 patch("file_downloader.tqdm", return_value=progress):
                result = download_file("https://example.org/file", folder)

            self.assertEqual(result.name, "report (1).zip")
            self.assertEqual(result.read_bytes(), b"abcdef")
            self.assertEqual(existing.read_bytes(), b"old")
            self.assertEqual(progress.updates, [3, 3])
            self.assertEqual(get.call_args.kwargs["timeout"], (10, 60))
            self.assertFalse(result.with_name(result.name + ".part").exists())

    def test_custom_filename_is_sanitized(self):
        with tempfile.TemporaryDirectory(dir=TEST_TEMP_DIR) as directory:
            response = FakeResponse([b"data"], {"Content-Length": "4"})
            with patch("file_downloader.requests.get", return_value=response), \
                 patch("file_downloader.tqdm", return_value=FakeProgress()):
                result = download_file("https://example.org/file", Path(directory), "../unsafe?.bin")
            self.assertEqual(result.parent, Path(directory))
            self.assertEqual(result.name, ".._unsafe_.bin")

    def test_interrupted_download_removes_partial_file(self):
        with tempfile.TemporaryDirectory(dir=TEST_TEMP_DIR) as directory:
            folder = Path(directory)
            response = FakeResponse([b"partial", requests.ConnectionError("network interrupted")],
                                    {"Content-Length": "20"})
            with patch("file_downloader.requests.get", return_value=response), \
                 patch("file_downloader.tqdm", return_value=FakeProgress()):
                with self.assertRaises(requests.ConnectionError):
                    download_file("https://example.org/big.bin", folder)

            self.assertEqual(list(folder.iterdir()), [])

    def test_keyboard_interrupt_removes_partial_file(self):
        with tempfile.TemporaryDirectory(dir=TEST_TEMP_DIR) as directory:
            folder = Path(directory)
            response = FakeResponse([b"partial", KeyboardInterrupt()], {"Content-Length": "20"})
            with patch("file_downloader.requests.get", return_value=response), \
                 patch("file_downloader.tqdm", return_value=FakeProgress()):
                with self.assertRaises(KeyboardInterrupt):
                    download_file("https://example.org/big.bin", folder)

            self.assertEqual(list(folder.iterdir()), [])

    def test_incomplete_response_does_not_create_final_file(self):
        with tempfile.TemporaryDirectory(dir=TEST_TEMP_DIR) as directory:
            folder = Path(directory)
            response = FakeResponse([b"short"], {"Content-Length": "20"})
            with patch("file_downloader.requests.get", return_value=response), \
                 patch("file_downloader.tqdm", return_value=FakeProgress()):
                with self.assertRaises(OSError):
                    download_file("https://example.org/big.bin", folder)

            self.assertEqual(list(folder.iterdir()), [])

    def test_invalid_url_is_rejected_before_network_request(self):
        with patch("file_downloader.requests.get") as get:
            with self.assertRaises(ValueError):
                download_file("file:///etc/passwd", Path("unused"))
        get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
