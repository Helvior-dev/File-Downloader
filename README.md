# File Downloader 📥

A lightweight Python CLI tool for downloading files from direct URLs with streaming download, automatic filename detection, and real-time progress tracking.

## 🚀 Features
- **Memory Efficient**: Uses HTTP chunk streaming (`8 KB` chunks) to handle large file downloads without consuming excessive RAM.
- **Smart Filename Detection**: Automatically extracts the original filename from HTTP `Content-Disposition` headers or the URL path.
- **Custom Filename Option**: Allows specifying a custom target filename before starting the download.
- **Real-Time Progress Bar**: Interactive progress bar powered by `tqdm` showing downloaded size, total file size, and download speed.
- **User-Agent Spoofing**: Includes standard browser request headers to prevent server-side access blocks.
- **Default Output Folder**: Saves files directly to the user's OS `Downloads` directory.

## 🛠️ Installation & Setup

1. **Navigate to project directory**:
   ```bash
   cd "File downloader"
   ```

2. **Create & activate virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run**:
   ```bash
   python file_downloader.py
   ```

## 📝 Usage Example
When executed:
1. Enter the direct file URL (e.g., `https://example.com/archive.zip`).
2. Optionally enter a custom filename (or press Enter to use the default detected filename).
3. Monitor the download progress bar in your terminal.
