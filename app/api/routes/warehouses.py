from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.database import get_db
from app.models.user import UserRole
from app.models.warehouse import Warehouse
from app.schemas.warehouse import WarehouseCreate, WarehouseRead

router = APIRouter(prefix="/warehouses", tags=["warehouses"])


@router.get(
    "",
    response_model=list[WarehouseRead],
    dependencies=[Depends(require_role(UserRole.admin, UserRole.warehouse_staff))],
)
def list_warehouses(db: Session = Depends(get_db)) -> list[Warehouse]:
    return db.query(Warehouse).order_by(Warehouse.name).all()


@router.post(
    "",
    response_model=WarehouseRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.admin))],
)
def create_warehouse(payload: WarehouseCreate, db: Session = Depends(get_db)) -> Warehouse:
    warehouse = Warehouse(name=payload.name, location=payload.location)
    db.add(warehouse)
    db.commit()
    db.refresh(warehouse)
    return warehouse
