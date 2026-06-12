from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, File, Form, UploadFile, status

from app.api.v1.deps import IngestUC, SourceUC
from app.schemas.common import ListResponse
from app.schemas.source import SourceOut

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("", response_model=ListResponse[SourceOut])
async def list_sources(usecase: SourceUC):
    items = await usecase.list()
    return ListResponse(items=items, total=len(items))


@router.post("", response_model=SourceOut, status_code=status.HTTP_201_CREATED)
async def upload_source(
    usecase: SourceUC,
    ingest: IngestUC,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
):
    data = await file.read()
    source = await usecase.create_from_upload(
        filename=file.filename or "upload.txt",
        data=data,
        mime_type=file.content_type,
        title=title,
    )
    background_tasks.add_task(ingest.run, source.id)
    return source


@router.get("/{source_id}", response_model=SourceOut)
async def get_source(source_id: str, usecase: SourceUC):
    return await usecase.get(source_id)


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(source_id: str, usecase: SourceUC, ingest: IngestUC):
    await usecase.delete(source_id, ingest)


@router.post("/{source_id}/reingest", response_model=SourceOut)
async def reingest_source(
    source_id: str, usecase: SourceUC, ingest: IngestUC, background_tasks: BackgroundTasks
):
    source = await usecase.mark_pending(source_id)
    background_tasks.add_task(ingest.run, source_id)
    return source
