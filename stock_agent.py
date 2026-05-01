import requests
import os
import random

class StockAgent:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("PEXELS_API_KEY")
        self.base_url = "https://api.pexels.com/videos"
        self.download_dir = os.path.join("assets", "stock")
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)

    def search_and_download(self, query, orientation="portrait", duration_min=5):
        """
        Searches Pexels and downloads a video.
        Returns path to downloaded file or None.
        """
        if not self.api_key:
            print("⚠️ No Pexels API Key found. Skipping stock search.")
            return None, "Missing API Key"

        headers = {"Authorization": self.api_key}
        params = {
            "query": query,
            "per_page": 5,
            "orientation": orientation, 
            "size": "medium" 
        }

        try:
            print(f"🎬 Searching Pexels for: '{query}'...")
            response = requests.get(f"{self.base_url}/search", headers=headers, params=params)
            
            if response.status_code == 401:
                print("❌ Pexels API Error: Unauthorized (Invalid Key)")
                return None, "Invalid API Key"
            
            response.raise_for_status()
            data = response.json()

            if not data.get("videos"):
                print("No videos found.")
                return None, "No videos found"

            # Pick a random video from top 5 to vary it up
            video_data = random.choice(data["videos"])
            video_files = video_data["video_files"]
            
            # Find best quality fit (closest to 1080p width or height?)
            # Usually we want HD. Let's sort by width (desc) and pick first valid
            # Actually, Pexels gives different renditions.
            best_file = None
            for f in video_files:
                # Prefer HD
                if f["width"] >= 720:
                    best_file = f
                    break
            if not best_file:
                best_file = video_files[0]

            download_url = best_file["link"]
            file_ext = download_url.split('.')[-1].split('?')[0] # sanitize
            if len(file_ext) > 4: file_ext = "mp4" # fallback
            
            safe_query = "".join([c for c in query if c.isalnum()])
            filename = f"{safe_query}_{video_data['id']}.{file_ext}"
            filepath = os.path.join(self.download_dir, filename)

            # Check if likely already exists
            if os.path.exists(filepath):
                print(f"Using cached file: {filepath}")
                return filepath, None

            print(f"⬇️ Downloading stock video to {filepath}...")
            with requests.get(download_url, stream=True) as r:
                r.raise_for_status()
                with open(filepath, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            
            return filepath, None

        except Exception as e:
            print(f"Error fetching stock footage: {e}")
            return None, str(e)

if __name__ == "__main__":
    # Test
    # Key needed for test
    pass
