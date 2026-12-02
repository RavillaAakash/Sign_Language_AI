from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional, List

from app.services.video_service import (
    ingest_video,
    get_video_stream,
    encode_video,
    list_videos
)

router = APIRouter(
    prefix="/video",
    tags=["Video Management Service"]
)


@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    title: Optional[str] = Form("New Sign Language Video"),
    category: Optional[str] = Form("General Sign Language")
):
    """Uploads and registers sign language instructional videos."""
    contents = await file.read()
    record = ingest_video(
        title=title,
        category=category,
        filename=file.filename,
        file_bytes=contents
    )
    return {
        "status": "success",
        "message": "Video uploaded and cataloged successfully",
        "video": record
    }


@router.get("/catalog")
def get_video_catalog(category: Optional[str] = None):
    """Returns the list of instructional videos available for streaming."""
    return {
        "count": len(list_videos(category)),
        "videos": list_videos(category)
    }


@router.get("/stream/{video_id}")
def stream_video(video_id: str):
    """Retrieves streaming endpoints, CDN URLs, and adaptive bitrate stream info for a video."""
    stream_info = get_video_stream(video_id)
    return stream_info


@router.post("/encode/{video_id}")
def trigger_encoding(video_id: str, target_resolution: Optional[str] = "720p"):
    """Triggers video transcoding & HLS packaging."""
    result = encode_video(video_id, target_resolution)
    return result


@router.get("/thumbnail/{video_id}")
def get_thumbnail(video_id: str):
    """Retrieves thumbnail URL and preview frame metadata for a video."""
    return {
        "video_id": video_id,
        "thumbnail_url": f"https://cdn.signlanguage-ai.internal/thumbnails/{video_id}.jpg",
        "preview_frames": [
            f"https://cdn.signlanguage-ai.internal/thumbnails/{video_id}_frame_01.jpg",
            f"https://cdn.signlanguage-ai.internal/thumbnails/{video_id}_frame_02.jpg",
            f"https://cdn.signlanguage-ai.internal/thumbnails/{video_id}_frame_03.jpg"
        ]
    }
