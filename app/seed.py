"""Seed an admin user and a small sample catalog for local development/demo.

Usage: python -m app.seed
"""

from app.database import SessionLocal
from app.models import Box, Category, Item, Product, User, UserRole, Warehouse
from app.security import hash_password


def seed() -> None:
    db = SessionLocal()
    try:
        admin_email = "admin@wareapi.example.com"
        if db.query(User).filter(User.email == admin_email).first() is None:
            db.add(
                User(
                    email=admin_email,
                    password_hash=hash_password("ChangeMe123!"),
                    role=UserRole.admin,
                )
            )
            print(f"Created admin user: {admin_email} / ChangeMe123!")

        staff_email = "staff@wareapi.example.com"
        if db.query(User).filter(User.email == staff_email).first() is None:
            db.add(
                User(
                    email=staff_email,
                    password_hash=hash_password("ChangeMe123!"),
                    role=UserRole.warehouse_staff,
                )
            )
            print(f"Created warehouse_staff user: {staff_email} / ChangeMe123!")

        db.commit()

        if db.query(Warehouse).count() == 0:
            warehouse = Warehouse(name="Main Warehouse", location="123 Industrial Way")
            db.add(warehouse)
            db.commit()
            db.refresh(warehouse)

            box = Box(warehouse_id=warehouse.id, label="A1", location_note="Aisle A, Shelf 1")
            db.add(box)

            category = Category(name="Hardware")
            db.add(category)
            db.commit()
            db.refresh(box)
            db.refresh(category)

            product = Product(
                name="Hex Bolt M8x40",
                description="Stainless steel hex bolt, M8 x 40mm",
                category_id=category.id,
                sku="HB-M8-40",
            )
            db.add(product)
            db.commit()
            db.refresh(product)

            db.add(Item(product_id=product.id, box_id=box.id, quantity=250))
            db.commit()

            print("Seeded sample warehouse/box/category/product/item")

        print("Seed complete.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
