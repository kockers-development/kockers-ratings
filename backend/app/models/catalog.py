import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.user import utcnow


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="approved", nullable=False)
    created_by: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rubric_preset: Mapped[str] = mapped_column(
        String(32), default="media", nullable=False
    )
    custom_criteria_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    meta_template: Mapped[str] = mapped_column(
        String(32), default="none", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    subcategories = relationship(
        "Subcategory", back_populates="category", cascade="all, delete-orphan"
    )
    creator = relationship("User")


class Subcategory(Base):
    __tablename__ = "subcategories"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("categories.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(20), default="approved", nullable=False)
    created_by: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    category = relationship("Category", back_populates="subcategories")
    creator = relationship("User")
    items = relationship(
        "Item", back_populates="subcategory", cascade="all, delete-orphan"
    )


class Photo(Base):
    __tablename__ = "photos"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    path: Mapped[str] = mapped_column(String(500), nullable=False)
    thumbnail_path: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class Creator(Base):
    __tablename__ = "creators"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(
        String(160), unique=True, index=True, nullable=False
    )
    kind: Mapped[str] = mapped_column(
        String(32), default="creator", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class Item(Base):
    __tablename__ = "items"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    subcategory_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("subcategories.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    photo_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("photos.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_by: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    item_kind: Mapped[str] = mapped_column(
        String(20), default="item", nullable=False
    )
    parent_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("items.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    position: Mapped[int | None] = mapped_column(Integer, nullable=True)
    release_year: Mapped[int | None] = mapped_column(
        Integer, index=True, nullable=True
    )
    creator_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("creators.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    meta_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    subcategory = relationship("Subcategory", back_populates="items")
    photo = relationship("Photo")
    creator = relationship("User")
    parent = relationship(
        "Item", remote_side="Item.id", back_populates="children"
    )
    children = relationship(
        "Item",
        back_populates="parent",
        order_by="Item.position.asc().nullslast(), Item.created_at.asc()",
    )
    item_creator = relationship("Creator")
    ratings = relationship(
        "Rating", back_populates="item", cascade="all, delete-orphan"
    )
    favorites = relationship(
        "Favorite", back_populates="item", cascade="all, delete-orphan"
    )


class ItemSubgenre(Base):
    __tablename__ = "item_subgenres"

    item_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("items.id", ondelete="CASCADE"),
        primary_key=True,
    )
    subcategory_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("subcategories.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )
