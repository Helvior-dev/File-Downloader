# File Downloader

Download files from direct HTTP and HTTPS links using a small Python command-line tool. It streams data to disk, shows progress, and uses safe filenames.

## Features

- Streams downloads instead of loading entire files into memory.
- Reads filenames from HTTP headers or the URL; an optional custom filename is supported.
- Reports download progress and speed in the terminal.
- Saves files to the user's `Downloads` folder and avoids overwriting existing files.
- Writes to a temporary file and only creates the final file after the download completes.
- Supports HTTP and HTTPS links.

## Requirements

- Python 3.10 or newer
- Packages listed in `requirements.txt`

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/Helvior-dev/File-Downloader.git
   cd File-Downloader
   ```

2. Create and activate a virtual environment:
   - Windows PowerShell:
     ```powershell
      python -m venv venv
      .\venv\Scripts\Activate.ps1
     ```
   - Linux or macOS:
     ```bash
      python3 -m venv venv
      source venv/bin/activate
     ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the downloader:
   ```bash
   python file_downloader.py
   ```

## Usage

Run `python file_downloader.py`, enter a direct HTTP or HTTPS URL, and optionally provide a filename. Downloads are saved in the `Downloads` folder. If the filename already exists, a numbered suffix is added rather than replacing the existing file.
