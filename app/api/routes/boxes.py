from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.database import get_db
from app.models.box import Box
from app.models.user import UserRole
from app.models.warehouse import Warehouse
from app.schemas.box import BoxCreate, BoxRead

router = APIRouter(prefix="/boxes", tags=["boxes"])


@router.get(
    "",
    response_model=list[BoxRead],
    dependencies=[Depends(require_role(UserRole.admin, UserRole.warehouse_staff))],
)
def list_boxes(warehouse_id: int | None = None, db: Session = Depends(get_db)) -> list[Box]:
    query = db.query(Box)
    if warehouse_id is not None:
        query = query.filter(Box.warehouse_id == warehouse_id)
    return query.order_by(Box.id).all()


@router.post(
    "",
    response_model=BoxRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.admin))],
)
def create_box(payload: BoxCreate, db: Session = Depends(get_db)) -> Box:
    if db.get(Warehouse, payload.warehouse_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="warehouse_id does not exist")

    box = Box(warehouse_id=payload.warehouse_id, label=payload.label, location_note=payload.location_note)
    db.add(box)
    db.commit()
    db.refresh(box)
    return box
