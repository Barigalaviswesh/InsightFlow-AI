from fastapi import APIRouter, HTTPException

from backend.app.database.crud import (
    get_all_analysis,
    get_analysis_by_id,
    delete_analysis
)

router = APIRouter(
    prefix="/history",
    tags=["History"]
)


@router.get("/")
def history():

    return get_all_analysis()


@router.get("/{analysis_id}")
def history_by_id(analysis_id: int):

    analysis = get_analysis_by_id(analysis_id)

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    return analysis


@router.delete("/{analysis_id}")
def delete(analysis_id: int):

    deleted = delete_analysis(analysis_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    return {
        "message": "Analysis deleted successfully"
    }