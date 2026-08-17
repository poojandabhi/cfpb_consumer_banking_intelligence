from pathlib import Path
import json
import requests

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "settings.json"

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def download_file(url: str, destination: Path, chunk_size: int = 1024 * 1024):
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp_path = destination.with_suffix(destination.suffix + ".part")

    with requests.get(url, stream=True, timeout=120) as response:
        response.raise_for_status()
        with open(temp_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)

    temp_path.replace(destination)
    return destination

def main():
    cfg = load_config()
    destination = ROOT / "data" / "raw" / cfg["raw_filename"]
    path = download_file(cfg["bulk_url"], destination)
    print(f"Downloaded: {path}")

if __name__ == "__main__":
    main()
