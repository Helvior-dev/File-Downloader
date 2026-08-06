import os
import re
import requests
from tqdm import tqdm

def get_filename_from_cd(cd):
    if not cd:
        return None
    fname = re.findall(r'filename\*=UTF-8\'\'(.+)', cd)
    if fname:
        return fname[0]
    fname = re.findall(r'filename="?([^";]+)"?', cd)
    if fname:
        return fname[0]
    return None

def main():
    downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(downloads_path, exist_ok=True)

    file_url = input("Enter file URL: ").strip()
    if not file_url:
        print("URL cannot be empty.")
        return

    default_name = file_url.split("/")[-1].split("?")[0] or "downloaded_file"
    custom_name = input(f"Enter filename (press Enter for default '{default_name}'): ").strip()
    file_name = custom_name if custom_name else default_name
    
    save_path = os.path.join(downloads_path, file_name)

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(file_url, headers=headers, stream=True)
        response.raise_for_status()

        # Try getting filename from header if user didn't specify custom name
        if not custom_name:
            cd_name = get_filename_from_cd(response.headers.get("Content-Disposition"))
            if cd_name:
                file_name = cd_name
                save_path = os.path.join(downloads_path, file_name)

        total_size = int(response.headers.get("content-length", 0))

        print(f"\nDownloading to: {save_path}")
        
        with open(save_path, "wb") as f, tqdm(
            desc=file_name,
            total=total_size,
            unit="iB",
            unit_scale=True,
            unit_divisor=1024,
            disable=total_size == 0
        ) as bar:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    if total_size > 0:
                        bar.update(len(chunk))

        print(f"\n✅ File successfully saved to: {save_path}")

    except requests.exceptions.RequestException as e:
        print(f"\n❌ Download error: {e}")

if __name__ == "__main__":
    main()
    input("\nPress Enter to exit...")

