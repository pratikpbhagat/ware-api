from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.database import get_db
from app.models.category import Category
from app.models.product import Product
from app.models.user import UserRole
from app.schemas.common import PaginatedResponse
from app.schemas.product import ProductCreate, ProductDetailRead, ProductRead, ProductUpdate

router = APIRouter(prefix="/products", tags=["products"])

_staff_and_admin = Depends(require_role(UserRole.admin, UserRole.warehouse_staff))
_admin_only = Depends(require_role(UserRole.admin))


@router.get("", response_model=PaginatedResponse[ProductRead], dependencies=[_staff_and_admin])
def list_products(
    q: str | None = Query(default=None, description="Search by product name"),
    category_id: int | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ProductRead]:
    query = db.query(Product).filter(Product.deleted_at.is_(None))

    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)

    total_count = query.count()
    items = (
        query.order_by(Product.id).offset((page - 1) * page_size).limit(page_size).all()
    )

    return PaginatedResponse[ProductRead](items=items, total_count=total_count, page=page, page_size=page_size)


@router.get("/{product_id}", response_model=ProductDetailRead, dependencies=[_staff_and_admin])
def get_product(product_id: int, db: Session = Depends(get_db)) -> Product:
    product = db.query(Product).filter(Product.id == product_id, Product.deleted_at.is_(None)).first()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED, dependencies=[_admin_only])
def create_product(payload: ProductCreate, db: Session = Depends(get_db)) -> Product:
    if db.query(Product).filter(Product.sku == payload.sku).first() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A product with this SKU already exists")

    if payload.category_id is not None and db.get(Category, payload.category_id) is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="category_id does not exist")

    product = Product(
        name=payload.name,
        description=payload.description,
        category_id=payload.category_id,
        sku=payload.sku,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductRead, dependencies=[_admin_only])
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)) -> Product:
    product = db.query(Product).filter(Product.id == product_id, Product.deleted_at.is_(None)).first()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    update_data = payload.model_dump(exclude_unset=True)

    if "sku" in update_data and update_data["sku"] != product.sku:
        if db.query(Product).filter(Product.sku == update_data["sku"]).first() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="A product with this SKU already exists"
            )

    if "category_id" in update_data and update_data["category_id"] is not None:
        if db.get(Category, update_data["category_id"]) is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="category_id does not exist")

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[_admin_only])
def delete_product(product_id: int, db: Session = Depends(get_db)) -> None:
    product = db.query(Product).filter(Product.id == product_id, Product.deleted_at.is_(None)).first()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    product.deleted_at = datetime.now(timezone.utc)
    db.commit()
