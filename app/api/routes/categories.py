from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.database import get_db
from app.models.category import Category
from app.models.user import UserRole
from app.schemas.category import CategoryCreate, CategoryRead

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryRead], dependencies=[Depends(require_role(UserRole.admin, UserRole.warehouse_staff))])
def list_categories(db: Session = Depends(get_db)) -> list[Category]:
    return db.query(Category).order_by(Category.name).all()


@router.post(
    "",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.admin))],
)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)) -> Category:
    if payload.parent_category_id is not None:
        parent = db.get(Category, payload.parent_category_id)
        if parent is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="parent_category_id does not exist")

    category = Category(name=payload.name, parent_category_id=payload.parent_category_id)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category
