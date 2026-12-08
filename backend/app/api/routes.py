"""API endpoints. Frontend ke saath contract wohi hai jo pehle tha."""
import os

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.config import UPLOAD_DIR
from app.schemas import UserAnswers
from app.services.cleaning_service import process_dataframe
from app.services.question_service import generate_questions
from app.services.summary_service import generate_summary
from app.utils.data_analyzer import analyze_dataframe, get_preview
from app.utils.file_handler import (
    generate_file_id,
    validate_file_id,
    load_dataframe,
    save_output,
    save_upload,
    validate_file,
)

router = APIRouter()

# file_id -> questions (in-memory; server restart pe khali ho jata hai)
questions_store: dict[str, list] = {}


@router.get("/")
def root():
    return {"message": "DataMind AI API is running"}


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    ext = validate_file(file)
    file_id = generate_file_id()
    await save_upload(file, file_id, ext)
    df, _ = load_dataframe(file_id)

    analysis = analyze_dataframe(df)
    preview = get_preview(df, rows=5)

    column_info = [
        {
            "name": col["name"],
            "dtype": col["dtype"],
            "missing_count": col["missing_count"],
            "missing_pct": col["missing_pct"],
            "type_category": col["type_category"],
            "sample_values": col["sample_values"],
        }
        for col in analysis["columns"]
    ]

    return {
        "file_id": file_id,
        "filename": file.filename,
        "rows": analysis["total_rows"],
        "columns": analysis["total_columns"],
        "duplicate_rows": analysis["duplicate_rows"],
        "total_missing": analysis["total_missing"],
        "preview": preview,
        "column_info": column_info,
    }


@router.get("/questions/{file_id}")
async def get_questions(file_id: str):
    df, _ = load_dataframe(file_id)
    analysis = analyze_dataframe(df)
    questions = await generate_questions(analysis)  # LangChain chain (service ke andar)

    # /process ko column mapping chahiye, isliye yaad rakh lo
    questions_store[file_id] = questions

    return {"file_id": file_id, "questions": questions}


@router.post("/process")
async def process_file(body: UserAnswers):
    df, _ = load_dataframe(body.file_id)
    questions = questions_store.get(body.file_id, [])

    cleaned_df, stats = process_dataframe(df, body.answers, questions)
    save_output(cleaned_df, body.file_id, body.output_format)
    summary = await generate_summary(stats)  # LangChain chain

    return {
        "success": True,
        "message": "File processed successfully",
        "download_url": f"/download/{body.file_id}/{body.output_format}",
        "summary": summary,
        "stats": stats,
    }


@router.get("/download/{file_id}/{fmt}")
async def download_file(file_id: str, fmt: str):
    if fmt not in {"csv", "xlsx"}:
        raise HTTPException(status_code=400, detail="Invalid format")
    ext = ".csv" if fmt == "csv" else ".xlsx"
    file_id = validate_file_id(file_id)
    path = os.path.join(UPLOAD_DIR, f"{file_id}_output{ext}")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    media_type = (
        "text/csv"
        if fmt == "csv"
        else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    return FileResponse(path, media_type=media_type, filename=f"cleaned_data{ext}")
