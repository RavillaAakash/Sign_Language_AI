from fastapi import APIRouter, HTTPException
from typing import Optional, List

from app.services.dataset_service import (
    get_all_datasets,
    get_dataset_details,
    get_dataset_sample_data
)

router = APIRouter(
    prefix="/datasets",
    tags=["Sign Language Datasets"]
)


@router.get("/")
def list_datasets():
    """Returns the catalog of integrated sign language datasets."""
    datasets = get_all_datasets()
    return {
        "count": len(datasets),
        "datasets": datasets
    }


@router.get("/{dataset_id}")
def get_dataset(dataset_id: str):
    """Returns details, classes, and supported AI model architectures for a dataset."""
    details = get_dataset_details(dataset_id)
    if not details:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")
    return details


@router.get("/{dataset_id}/samples")
def get_dataset_samples(dataset_id: str):
    """Returns sample feature structure, dimensionality, and inference benchmarks."""
    samples = get_dataset_sample_data(dataset_id)
    if "error" in samples:
        raise HTTPException(status_code=404, detail=samples["error"])
    return samples
