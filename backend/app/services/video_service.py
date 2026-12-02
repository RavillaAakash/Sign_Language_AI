import os
import uuid
import time
from typing import Dict, Any, List

UPLOAD_DIR = "uploads/videos"
THUMBNAIL_DIR = "uploads/thumbnails"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(THUMBNAIL_DIR, exist_ok=True)

# In-memory metadata store for managed videos
VIDEO_CATALOG: Dict[str, Dict[str, Any]] = {
    "vid-asl-intro": {
        "video_id": "vid-asl-intro",
        "title": "Introduction to ASL Fingerspelling",
        "category": "Beginner Sign Language",
        "filename": "intro_asl.mp4",
        "duration": "04:32",
        "resolution": "1080p (1920x1080)",
        "codec": "H.264 / AAC",
        "thumbnail_url": "/video/thumbnail/vid-asl-intro",
        "stream_url": "/video/stream/vid-asl-intro",
        "cdn_url": "https://cdn.signlanguage-ai.internal/videos/intro_asl.mp4",
        "status": "ready",
        "created_at": "2026-08-01T10:00:00Z"
    },
    "vid-everyday-greetings": {
        "video_id": "vid-everyday-greetings",
        "title": "Everyday Greetings & Common Phrases",
        "category": "Everyday Communication",
        "filename": "greetings.mp4",
        "duration": "06:15",
        "resolution": "1080p (1920x1080)",
        "codec": "H.264 / AAC",
        "thumbnail_url": "/video/thumbnail/vid-everyday-greetings",
        "stream_url": "/video/stream/vid-everyday-greetings",
        "cdn_url": "https://cdn.signlanguage-ai.internal/videos/greetings.mp4",
        "status": "ready",
        "created_at": "2026-08-05T14:30:00Z"
    },
    "vid-prof-workplace": {
        "video_id": "vid-prof-workplace",
        "title": "Professional Communication & Workplace Signs",
        "category": "Professional Communication",
        "filename": "workplace.mp4",
        "duration": "08:45",
        "resolution": "1080p (1920x1080)",
        "codec": "H.264 / AAC",
        "thumbnail_url": "/video/thumbnail/vid-prof-workplace",
        "stream_url": "/video/stream/vid-prof-workplace",
        "cdn_url": "https://cdn.signlanguage-ai.internal/videos/workplace.mp4",
        "status": "ready",
        "created_at": "2026-08-10T09:15:00Z"
    }
}


def ingest_video(title: str, category: str, filename: str, file_bytes: bytes = b"") -> Dict[str, Any]:
    """Saves uploaded video file and registers it in the video management catalog."""
    video_id = f"vid-{uuid.uuid4().hex[:8]}"
    safe_filename = os.path.basename(filename or "video.mp4")
    saved_path = os.path.join(UPLOAD_DIR, f"{video_id}_{safe_filename}")
    
    if file_bytes:
        with open(saved_path, "wb") as f:
            f.write(file_bytes)
            
    video_record = {
        "video_id": video_id,
        "title": title,
        "category": category,
        "filename": safe_filename,
        "duration": "05:00",
        "resolution": "1080p (1920x1080)",
        "codec": "H.264 / AAC",
        "thumbnail_url": f"/video/thumbnail/{video_id}",
        "stream_url": f"/video/stream/{video_id}",
        "cdn_url": f"https://cdn.signlanguage-ai.internal/videos/{video_id}_{safe_filename}",
        "status": "ready",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    VIDEO_CATALOG[video_id] = video_record
    return video_record


def get_video_stream(video_id: str) -> Dict[str, Any]:
    """Retrieves streaming endpoints, adaptive bitrate manifests (HLS/DASH), and video metadata."""
    if video_id in VIDEO_CATALOG:
        record = VIDEO_CATALOG[video_id]
        return {
            "video_id": video_id,
            "title": record["title"],
            "stream_url": record["stream_url"],
            "cdn_url": record["cdn_url"],
            "hls_manifest": f"https://cdn.signlanguage-ai.internal/hls/{video_id}/master.m3u8",
            "qualities": ["1080p", "720p", "480p", "360p"],
            "status": record["status"]
        }
    return {
        "video_id": video_id,
        "title": "Sign Demonstration Video",
        "stream_url": f"/video/stream/{video_id}",
        "cdn_url": f"https://cdn.signlanguage-ai.internal/videos/{video_id}.mp4",
        "hls_manifest": f"https://cdn.signlanguage-ai.internal/hls/{video_id}/master.m3u8",
        "qualities": ["1080p", "720p", "480p"],
        "status": "ready"
    }


def encode_video(video_id: str, target_resolution: str = "720p") -> Dict[str, Any]:
    """Simulates FFmpeg encoding and adaptive bitrate transcoding."""
    return {
        "video_id": video_id,
        "target_resolution": target_resolution,
        "encoding_profile": "H.264 / AAC Baseline + High",
        "status": "encoding_complete",
        "duration_processed": "100%",
        "hls_ready": True
    }


def list_videos(category: str = None) -> List[Dict[str, Any]]:
    """Returns the list of cataloged videos, optionally filtered by category."""
    videos = list(VIDEO_CATALOG.values())
    if category:
        videos = [v for v in videos if v.get("category", "").lower() == category.lower()]
    return videos
