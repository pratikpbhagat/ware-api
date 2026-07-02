from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.database import get_db
from app.models.audit_log import AuditLog
from app.models.box import Box
from app.models.item import Item
from app.models.product import Product
from app.models.user import User, UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.item import AuditLogRead, ItemCreate, ItemRead, QuantityAdjustRequest

router = APIRouter(prefix="/items", tags=["items"])

_staff_and_admin = Depends(require_role(UserRole.admin, UserRole.warehouse_staff))
_admin_only = Depends(require_role(UserRole.admin))


@router.get("/{item_id}", response_model=ItemRead, dependencies=[_staff_and_admin])
def get_item(item_id: int, db: Session = Depends(get_db)) -> Item:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED, dependencies=[_admin_only])
def create_item(payload: ItemCreate, db: Session = Depends(get_db)) -> Item:
    if db.get(Product, payload.product_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="product_id does not exist")
    if db.get(Box, payload.box_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="box_id does not exist")

    item = Item(product_id=payload.product_id, box_id=payload.box_id, quantity=payload.quantity)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.post(
    "/{item_id}/quantity",
    response_model=ItemRead,
    dependencies=[_staff_and_admin],
    summary="Adjust item quantity",
    description=(
        "Sets the item's quantity to `new_quantity` and writes a corresponding `audit_log` row "
        "in the same database transaction — the quantity update and its audit entry always "
        "succeed or fail together."
    ),
)
def adjust_quantity(
    item_id: int,
    payload: QuantityAdjustRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.warehouse_staff)),
) -> Item:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    old_quantity = item.quantity
    new_quantity = payload.new_quantity

    # Quantity update and audit row must succeed or fail together: both writes
    # happen on the same session, and any exception in this block causes the
    # whole request to roll back rather than leave a quantity change unaudited.
    try:
        item.quantity = new_quantity
        db.add(item)

        audit_entry = AuditLog(
            item_id=item.id,
            changed_by=current_user.id,
            old_quantity=old_quantity,
            new_quantity=new_quantity,
            change_reason=payload.change_reason,
        )
        db.add(audit_entry)

        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(item)
    return item


@router.get("/{item_id}/audit", response_model=PaginatedResponse[AuditLogRead], dependencies=[_staff_and_admin])
def get_item_audit_log(
    item_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> PaginatedResponse[AuditLogRead]:
    if db.get(Item, item_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    query = db.query(AuditLog).filter(AuditLog.item_id == item_id).order_by(AuditLog.changed_at.desc())
    total_count = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return PaginatedResponse[AuditLogRead](items=items, total_count=total_count, page=page, page_size=page_size)
