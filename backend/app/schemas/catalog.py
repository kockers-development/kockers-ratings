from datetime import datetime
import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

VALID_RUBRIC_PRESETS = {"media", "music", "universal", "quick"}
VALID_META_TEMPLATES = {"none", "film", "music", "anime", "brand_year"}
VALID_ITEM_KINDS = {"item", "container"}
VALID_CREATOR_KINDS = {"artist", "director", "studio", "brand", "creator"}
VALID_CRITERIA_KEYS = (
    "idea",
    "quality",
    "emotion",
    "structure",
    "meaning",
    "re_experience",
    "impression",
)


def parse_custom_criteria(raw_json: str | None) -> dict[str, str] | None:
    """Safely parse `custom_criteria_json` into a clean criterion->label dict or None."""
    if not raw_json:
        return None
    try:
        data = json.loads(raw_json)
    except (TypeError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    cleaned: dict[str, str] = {}
    for key, val in data.items():
        if key in VALID_CRITERIA_KEYS and isinstance(val, str):
            text = val.strip()
            if text:
                cleaned[key] = text[:40]
    return cleaned or None


def _validate_custom_criteria_dict(
    value: dict[str, str] | None,
) -> dict[str, str] | None:
    if value is None:
        return None
    cleaned: dict[str, str] = {}
    for key, val in value.items():
        if key not in VALID_CRITERIA_KEYS:
            raise ValueError(f"Invalid criterion key: {key}")
        text = val.strip()
        if len(text) > 40:
            raise ValueError(
                f"Custom label for '{key}' must be at most 40 characters"
            )
        if text:
            cleaned[key] = text
    return cleaned or None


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
    rubric_preset: str = "media"
    custom_criteria: dict[str, str] | None = None
    meta_template: str = "none"

    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def _extract_custom_criteria(cls, data: Any) -> Any:
        if not isinstance(data, dict) and hasattr(data, "custom_criteria_json"):
            return {
                "id": data.id,
                "name": data.name,
                "rubric_preset": getattr(data, "rubric_preset", "media") or "media",
                "custom_criteria": parse_custom_criteria(
                    getattr(data, "custom_criteria_json", None)
                ),
                "meta_template": getattr(data, "meta_template", "none") or "none",
            }
        return data


class CreatorBrief(BaseModel):
    id: str
    name: str
    kind: str = "creator"

    model_config = ConfigDict(from_attributes=True)


class ChildItemBrief(BaseModel):
    id: str
    title: str
    description: str = ""
    position: int | None = None
    avg_result: float = 0.0
    ratings_count: int = 0
    icon: str = "dirt"
    user_result: float | None = None
    subcategory_id: str
    category_id: str
    release_year: int | None = None
    creator: CreatorBrief | None = None
    created_by: str | None = None


class ChildItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    position: int | None = Field(default=None, ge=1, le=1000)

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Title cannot be empty")
        return cleaned

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str) -> str:
        return value.strip()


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
    subgenres: list[SubcategoryBrief] = Field(default_factory=list)
    item_kind: str = "item"
    parent_id: str | None = None
    parent_title: str | None = None
    position: int | None = None
    children_count: int = 0
    children_avg_result: float = 0.0
    children_rated_count: int = 0
    user_children_avg_result: float | None = None
    user_children_rated_count: int = 0
    release_year: int | None = None
    creator: CreatorBrief | None = None
    meta: dict[str, Any] = Field(default_factory=dict)
    children: list[ChildItemBrief] = Field(default_factory=list)


class CreatorDetailOut(BaseModel):
    id: str
    name: str
    kind: str
    items_count: int
    items: list[ItemOut]


class ItemSearchResponse(BaseModel):
    items: list[ItemOut]
    total: int


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    rubric_preset: str = "universal"
    custom_criteria: dict[str, str] | None = None
    meta_template: str = "none"

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Category name cannot be empty")
        return cleaned

    @field_validator("rubric_preset")
    @classmethod
    def validate_rubric_preset(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if cleaned not in VALID_RUBRIC_PRESETS:
            raise ValueError(
                f"Invalid rubric_preset. Allowed: {', '.join(sorted(VALID_RUBRIC_PRESETS))}"
            )
        return cleaned

    @field_validator("meta_template")
    @classmethod
    def validate_meta_template(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if cleaned not in VALID_META_TEMPLATES:
            raise ValueError(
                f"Invalid meta_template. Allowed: {', '.join(sorted(VALID_META_TEMPLATES))}"
            )
        return cleaned

    @field_validator("custom_criteria")
    @classmethod
    def validate_custom_criteria(
        cls, value: dict[str, str] | None
    ) -> dict[str, str] | None:
        return _validate_custom_criteria_dict(value)


class CategoryUpdate(BaseModel):
    name: str | None = None
    rubric_preset: str | None = None
    custom_criteria: dict[str, str] | None = None
    meta_template: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2 or len(cleaned) > 120:
            raise ValueError("Category name must be between 2 and 120 characters")
        return cleaned

    @field_validator("rubric_preset")
    @classmethod
    def validate_rubric_preset(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().lower()
        if cleaned not in VALID_RUBRIC_PRESETS:
            raise ValueError(
                f"Invalid rubric_preset. Allowed: {', '.join(sorted(VALID_RUBRIC_PRESETS))}"
            )
        return cleaned

    @field_validator("meta_template")
    @classmethod
    def validate_meta_template(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().lower()
        if cleaned not in VALID_META_TEMPLATES:
            raise ValueError(
                f"Invalid meta_template. Allowed: {', '.join(sorted(VALID_META_TEMPLATES))}"
            )
        return cleaned

    @field_validator("custom_criteria")
    @classmethod
    def validate_custom_criteria(
        cls, value: dict[str, str] | None
    ) -> dict[str, str] | None:
        return _validate_custom_criteria_dict(value)


class CategoryOut(BaseModel):
    id: str
    name: str
    subcategories_count: int = 0
    items_count: int = 0
    created_by: str | None = None
    created_at: datetime
    rubric_preset: str = "media"
    custom_criteria: dict[str, str] | None = None
    meta_template: str = "none"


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
    rubric_preset: str = "media"
    custom_criteria: dict[str, str] | None = None
    meta_template: str = "none"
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
    rubric_preset: str = "media"
    custom_criteria: dict[str, str] | None = None
    meta_template: str = "none"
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
