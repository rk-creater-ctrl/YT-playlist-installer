import os
import re
from yt_dlp import YoutubeDL

def sanitize_filename(s):
    return re.sub(r'[<>:"/\\|?*\x00-\x1F]', '_', s).strip()

def get_playlist_info(url):
    ydl_opts = {
        'extract_flat': True,
        'skip_download': True,
        'quiet': True,
    }
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return info

def estimate_size(videos, audio_only=False):
    avg_size = 5 * 1024 * 1024 if audio_only else 50 * 1024 * 1024
    return len(videos) * avg_size

def download_playlist(url, out_dir, audio_only=False):
    if audio_only:
        format_str = 'bestaudio/best'
        postprocessors = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
    else:
        format_str = 'bestvideo+bestaudio/best'
        postprocessors = [{'key': 'FFmpegMerger'}]

    ydl_opts = {
        'format': format_str,
        'outtmpl': os.path.join(out_dir, '%(playlist_index)02d - %(title).100s.%(ext)s'),
        'noplaylist': False,
        'ignoreerrors': True,
        'quiet': False,
        'no_warnings': True,
        'postprocessors': postprocessors,
        'concurrent_fragment_downloads': 4,
        'embed_metadata': True,
    }

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def main():
    # Ask user for URL
    url = input("🔗 Enter YouTube playlist URL: ").strip()

    # Ask user: audio or video
    choice_type = input("Do you want Audio (mp3) or Video (mp4)? [a/v]: ").strip().lower()
    audio_only = (choice_type == "a")

    # Step 1: Get playlist info
    info = get_playlist_info(url)
    if not info:
        print("❌ Could not fetch playlist info.")
        return

    playlist_title = sanitize_filename(info.get("title", "yt_playlist"))
    videos = info.get("entries", [])
    count = len(videos)

    # Step 2: Estimate size
    est_size = estimate_size(videos, audio_only)
    est_mb = round(est_size / (1024*1024), 2)

    # Step 3: Ask confirmation
    print(f"\n📂 Playlist: {playlist_title}")
    print(f"🎬 Videos found: {count}")
    print(f"💾 Estimated size: ~{est_mb} MB")
    confirm = input("Proceed with download? (y/n): ").strip().lower()

    if confirm != "y":
        print("❌ Cancelled.")
        return

    # Step 4: Create output folder
    out_dir = os.path.join(os.getcwd(), playlist_title)
    os.makedirs(out_dir, exist_ok=True)

    # Step 5: Start downloading
    print("⬇️ Starting download...")
    download_playlist(url, out_dir, audio_only)
    print(f"\n✅ Done! Files saved in: {out_dir}")

if __name__ == "__main__":
    main()
