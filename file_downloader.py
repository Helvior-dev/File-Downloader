import os
import re
import sys
import tempfile
from email.header import decode_header
from pathlib import Path
from urllib.parse import unquote_to_bytes, urlsplit

import requests
from tqdm import tqdm


def get_filename_from_cd(content_disposition: str | None) -> str | None:
    if not content_disposition:
        return None

    extended = re.search(r"filename\*\s*=\s*([^;]+)", content_disposition, re.IGNORECASE)
    if extended:
        value = extended.group(1).strip().strip('"')
        parts = value.split("'", 2)
        if len(parts) == 3:
            encoding, _, encoded_name = parts
            try:
                return unquote_to_bytes(encoded_name).decode(encoding or "utf-8", errors="replace")
            except LookupError:
                pass

    regular = re.search(r'filename\s*=\s*(?:"((?:\\.|[^"])*)"|([^;]*))',
                        content_disposition, re.IGNORECASE)
    if not regular:
        return None
    value = (regular.group(1) if regular.group(1) is not None else regular.group(2)).strip()
    value = re.sub(r'\\([\\"])', r'\1', value)
    try:
        decoded = decode_header(value)
        return "".join(part.decode(encoding or "utf-8", errors="replace")
                       if isinstance(part, bytes) else part for part, encoding in decoded)
    except (LookupError, UnicodeError):
        return value


def get_filename_from_url(file_url: str) -> str:
    path = unquote_to_bytes(urlsplit(file_url).path.rsplit("/", 1)[-1]).decode("utf-8", errors="replace")
    return path or "downloaded_file"


def sanitize_filename(filename: str) -> str:
    """Make a server-provided or user-provided name safe for a local filename."""
    name = filename.replace("\\", "_").replace("/", "_")
    name = re.sub(r'[<>:"|?*\x00-\x1f]', "_", name).strip().rstrip(". ")
    if name in {"", ".", ".."}:
        return "downloaded_file"

    device_name = name.split(".", 1)[0].upper()
    if device_name in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"COM[1-9]|LPT[1-9]", device_name):
        name = f"_{name}"
    return name


def get_unique_path(directory: Path, filename: str) -> Path:
    path = directory / sanitize_filename(filename)
    if not path.exists():
        return path

    counter = 1
    while True:
        candidate = path.with_name(f"{path.stem} ({counter}){path.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def validate_url(file_url: str) -> None:
    parsed = urlsplit(file_url)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only valid HTTP and HTTPS URLs are supported.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing embedded credentials are not supported.")


def download_file(file_url: str, downloads_path: Path, custom_name: str = "") -> Path:
    validate_url(file_url)
    downloads_path.mkdir(parents=True, exist_ok=True)

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Encoding": "identity",
    }

    with requests.get(file_url, headers=headers, stream=True, timeout=(10, 60)) as response:
        response.raise_for_status()

        filename = custom_name or get_filename_from_cd(response.headers.get("Content-Disposition"))
        filename = sanitize_filename(filename or get_filename_from_url(file_url))
        save_path = get_unique_path(downloads_path, filename)
        partial_path = None

        raw_size = response.headers.get("Content-Length")
        try:
            total_size = int(raw_size) if raw_size else 0
        except ValueError:
            total_size = 0

        print(f"\nDownloading to: {save_path}")
        downloaded = 0
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix=f".{save_path.name}.", suffix=".part",
                dir=downloads_path, delete=False,
            ) as output:
                partial_path = Path(output.name)
                with tqdm(
                    desc=save_path.name,
                    total=total_size or None,
                    unit="B",
                    unit_scale=True,
                    unit_divisor=1024,
                ) as progress:
                    for chunk in response.iter_content(chunk_size=64 * 1024):
                        if chunk:
                            output.write(chunk)
                            downloaded += len(chunk)
                            progress.update(len(chunk))

            if total_size and downloaded != total_size:
                raise IOError("The downloaded file size does not match the server response.")
            partial_path.replace(save_path)
        except BaseException:
            if partial_path is not None:
                try:
                    partial_path.unlink(missing_ok=True)
                except OSError:
                    pass
            raise

    return save_path


def main() -> None:
    downloads_path = Path.home() / "Downloads"

    file_url = input("Enter file URL: ").strip()
    if not file_url:
        print("URL cannot be empty.")
        return

    try:
        default_name = get_filename_from_url(file_url)
    except ValueError:
        default_name = "downloaded_file"
    custom_name = input(f"Enter filename (press Enter for default '{default_name}'): ").strip()

    try:
        save_path = download_file(file_url, downloads_path, custom_name)
    except ValueError:
        print("Invalid URL. Enter a valid HTTP or HTTPS link.")
        return
    except requests.exceptions.HTTPError as error:
        status = error.response.status_code if error.response is not None else "unknown"
        print(f"Download failed: the server returned HTTP {status}.")
        return
    except requests.exceptions.RequestException:
        print("Download failed. Check the link and your internet connection, then try again.")
        return
    except OSError:
        print("Download failed because the file could not be saved.")
        return

    print(f"\nFile successfully saved to: {save_path}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nDownload cancelled.")
    if sys.stdin.isatty():
        try:
            input("\nPress Enter to exit...")
        except EOFError:
            pass
