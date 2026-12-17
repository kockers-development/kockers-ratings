from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PhotoOut(BaseModel):
    id: str
    url: str
    thumbnail_url: str


class RatingsAverages(BaseModel):
    idea: float = 0.0
    quality: float = 0.0
    emotion: float = 0.0
    structure: float = 0.0
    meaning: float = 0.0
    re_experience: float = 0.0
    impression: float = 0.0


class CategoryBrief(BaseModel):
    id: str
    name: str

    model_config = ConfigDict(from_attributes=True)


class SubcategoryBrief(BaseModel):
    id: str
    name: str
    category_id: str
    category: CategoryBrief | None = None

    model_config = ConfigDict(from_attributes=True)


class ItemBrief(BaseModel):
    id: str
    title: str
    subcategory_id: str
    category_id: str | None = None
    photo: PhotoOut | None = None


class ItemOut(BaseModel):
    id: str
    title: str
    description: str
    subcategory_id: str
    category_id: str | None = None
    subcategory_name: str | None = None
    category_name: str | None = None
    created_by: str | None = None
    created_at: datetime
    avg_result: float = 0.0
    ratings_count: int = 0
    avg_attributes: RatingsAverages
    icon: str = "dirt"
    is_favorite: bool = False
    season_badges: list[str] = Field(default_factory=list)
    photo: PhotoOut | None = None
    subcategory: SubcategoryBrief | None = None


class ItemSearchResponse(BaseModel):
    items: list[ItemOut]
    total: int


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Category name cannot be empty")
        return cleaned


class CategoryUpdate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2 or len(cleaned) > 120:
            raise ValueError("Category name must be between 2 and 120 characters")
        return cleaned


class CategoryOut(BaseModel):
    id: str
    name: str
    subcategories_count: int = 0
    items_count: int = 0
    created_by: str | None = None
    created_at: datetime


class SubcategorySummary(BaseModel):
    id: str
    name: str
    category_id: str
    items_count: int = 0
    created_by: str | None = None
    created_at: datetime


class CategoryDetailOut(BaseModel):
    id: str
    name: str
    created_by: str | None = None
    created_at: datetime
    subcategories: list[SubcategorySummary]


class SubcategoryWithItemsOut(BaseModel):
    id: str
    name: str
    category_id: str
    items_count: int = 0
    items: list[ItemOut] = Field(default_factory=list)


class PopularCategoryOut(BaseModel):
    id: str
    name: str
    created_at: datetime
    subcategories: list[SubcategoryWithItemsOut]
    items: list[ItemOut]


class SubcategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category_id: str

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Subcategory name cannot be empty")
        return cleaned


class SubcategoryUpdate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2 or len(cleaned) > 120:
            raise ValueError("Subcategory name must be between 2 and 120 characters")
        return cleaned


class SubcategoryOut(BaseModel):
    id: str
    name: str
    category_id: str
    items_count: int = 0
    created_by: str | None = None
    created_at: datetime


class SubcategoryDetailOut(BaseModel):
    id: str
    name: str
    category_id: str
    items_count: int = 0
    created_by: str | None = None
    created_at: datetime
    category: CategoryBrief
