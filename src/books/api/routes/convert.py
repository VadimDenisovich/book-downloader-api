from fastapi import APIRouter
from pydantic import BaseModel

from books.core.enums import Format

router = APIRouter()


class ConvertRequest(BaseModel):
    src_path: str
    dst_format: Format
    output_dir: str
    ocr: bool = False


@router.post("")
def submit_conversion(req: ConvertRequest) -> dict:
    from books.queue.tasks import convert_task

    task = convert_task.delay(req.src_path, req.dst_format.value, req.output_dir, req.ocr)
    return {"task_id": task.id}
