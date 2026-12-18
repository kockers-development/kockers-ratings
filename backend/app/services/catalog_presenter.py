from collections import defaultdict
from collections.abc import Sequence
import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import Creator, Item, ItemSubgenre, Photo, Subcategory
from app.models.progression import SeasonPick
from app.models.rating import Favorite, Rating
from app.models.social import RatingComment, RatingReaction
from app.models.user import User
from app.schemas.auth import UserBrief
from app.schemas.catalog import (
    CategoryBrief,
    ChildItemBrief,
    CreatorBrief,
    ItemBrief,
    ItemOut,
    PhotoOut,
    SubcategoryBrief,
    parse_custom_criteria,
)
from app.schemas.rating import ProfileRatingOut, RatingOut
from app.services.media import resolve_media_url
from app.services.ranking import get_items_rating_stats, get_rank_icon


def _norm_score(val: int | None) -> int | None:
    if val is None or val <= 0:
        return None
    return int(val)


def _parse_meta_json(raw: str | None) -> dict[str, Any]:
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def photo_to_out(photo: Photo | None) -> PhotoOut | None:
    """Convert a Photo ORM record into a public PhotoOut payload."""
    if photo is None:
        return None
    return PhotoOut(
        id=photo.id,
        url=resolve_media_url(photo.path) or "",
        thumbnail_url=resolve_media_url(photo.thumbnail_path) or "",
    )


def build_items_out(
    db: Session,
    items: Sequence[Item],
    current_user: User | None = None,
    include_children_list: bool = False,
) -> list[ItemOut]:
    """Build ItemOut payloads in bulk with zero N+1 rating, creator, or children queries."""
    if not items:
        return []

    item_ids = [item.id for item in items]
    stats_map = get_items_rating_stats(db, item_ids)

    favorite_ids: set[str] = set()
    if current_user is not None:
        favorite_ids = set(
            db.scalars(
                select(Favorite.item_id).where(
                    Favorite.user_id == current_user.id,
                    Favorite.item_id.in_(item_ids),
                )
            ).all()
        )

    season_picks_rows = db.execute(
        select(SeasonPick.item_id, SeasonPick.badge_label)
        .where(SeasonPick.item_id.in_(item_ids))
        .order_by(SeasonPick.year.asc(), SeasonPick.awarded_at.asc())
    ).all()
    season_badges_map: dict[str, list[str]] = {}
    for p_item_id, badge_label in season_picks_rows:
        season_badges_map.setdefault(p_item_id, []).append(badge_label)

    # Batch-fetch visible children and their stats for container items
    container_ids = [
        item.id
        for item in items
        if (getattr(item, "item_kind", "item") or "item") == "container"
    ]
    children_by_parent: dict[
        str,
        list[
            tuple[
                str,
                str,
                str,
                str,
                int | None,
                str,
                str,
                int | None,
                str | None,
                str | None,
            ]
        ],
    ] = defaultdict(list)
    all_child_ids: list[str] = []
    child_creator_ids: set[str] = set()
    if container_ids:
        child_rows = db.execute(
            select(
                Item.id,
                Item.title,
                Item.description,
                Item.parent_id,
                Item.position,
                Item.subcategory_id,
                Subcategory.category_id,
                Item.release_year,
                Item.creator_id,
                Item.created_by,
            )
            .join(Subcategory, Item.subcategory_id == Subcategory.id)
            .where(
                Item.parent_id.in_(container_ids),
                Item.is_hidden.is_(False),
            )
            .order_by(Item.position.asc().nullslast(), Item.created_at.asc())
        ).all()
        for row in child_rows:
            (
                c_id,
                c_title,
                c_desc,
                p_id,
                pos,
                sub_id,
                cat_id,
                c_year,
                c_creator_id,
                c_created_by,
            ) = row
            if p_id:
                children_by_parent[p_id].append(
                    (
                        c_id,
                        c_title,
                        c_desc or "",
                        p_id,
                        pos,
                        sub_id,
                        cat_id,
                        c_year,
                        c_creator_id,
                        c_created_by,
                    )
                )
                all_child_ids.append(c_id)
                if c_creator_id:
                    child_creator_ids.add(c_creator_id)

    # Batch-fetch creators referenced by items and their children
    creator_ids = {
        item.creator_id for item in items if getattr(item, "creator_id", None)
    } | child_creator_ids
    creators_map: dict[str, Creator] = {}
    if creator_ids:
        creators_map = {
            c.id: c
            for c in db.scalars(
                select(Creator).where(Creator.id.in_(creator_ids))
            ).all()
        }

    # Batch-fetch parent titles for child items
    parent_ids = {
        item.parent_id for item in items if getattr(item, "parent_id", None)
    }
    parent_titles_map: dict[str, str] = {}
    if parent_ids:
        parent_titles_map = dict(
            db.execute(
                select(Item.id, Item.title).where(Item.id.in_(parent_ids))
            ).all()
        )

    child_stats_map = (
        get_items_rating_stats(db, all_child_ids) if all_child_ids else {}
    )

    user_child_ratings: dict[str, float] = {}
    if include_children_list and all_child_ids and current_user is not None:
        user_child_ratings = {
            r_item_id: round(float(r_result), 2)
            for r_item_id, r_result in db.execute(
                select(Rating.item_id, Rating.result).where(
                    Rating.user_id == current_user.id,
                    Rating.item_id.in_(all_child_ids),
                    Rating.is_hidden.is_(False),
                )
            ).all()
        }

    # Batch-fetch secondary subgenres for all items
    subgenres_by_item: dict[str, list[Subcategory]] = defaultdict(list)
    subgenre_rows = db.execute(
        select(ItemSubgenre.item_id, Subcategory)
        .join(Subcategory, ItemSubgenre.subcategory_id == Subcategory.id)
        .where(ItemSubgenre.item_id.in_(item_ids))
        .order_by(Subcategory.name.asc())
    ).all()
    for sg_item_id, sg_subcat in subgenre_rows:
        subgenres_by_item[sg_item_id].append(sg_subcat)

    result: list[ItemOut] = []
    for item in items:
        stats = stats_map[item.id]
        subcat = item.subcategory
        cat = subcat.category if subcat is not None else None
        subcat_brief = (
            SubcategoryBrief(
                id=subcat.id,
                name=subcat.name,
                category_id=subcat.category_id,
                category=(
                    CategoryBrief(
                        id=cat.id,
                        name=cat.name,
                        rubric_preset=getattr(cat, "rubric_preset", "media") or "media",
                        custom_criteria=parse_custom_criteria(
                            getattr(cat, "custom_criteria_json", None)
                        ),
                        meta_template=getattr(cat, "meta_template", "none") or "none",
                    )
                    if cat
                    else None
                ),
            )
            if subcat is not None
            else None
        )

        item_kind = getattr(item, "item_kind", "item") or "item"
        parent_id = getattr(item, "parent_id", None)
        parent_title = parent_titles_map.get(parent_id) if parent_id else None
        creator_id = getattr(item, "creator_id", None)
        creator_obj = creators_map.get(creator_id) if creator_id else None
        creator_brief = (
            CreatorBrief(
                id=creator_obj.id, name=creator_obj.name, kind=creator_obj.kind
            )
            if creator_obj is not None
            else None
        )

        child_rows_for_item = (
            children_by_parent.get(item.id, []) if item_kind == "container" else []
        )
        children_count = len(child_rows_for_item)
        rated_child_scores = [
            child_stats_map[c_id].avg_result
            for c_id, *_ in child_rows_for_item
            if c_id in child_stats_map and child_stats_map[c_id].ratings_count > 0
        ]
        children_rated_count = len(rated_child_scores)
        children_avg_result = (
            round(sum(rated_child_scores) / children_rated_count, 2)
            if children_rated_count > 0
            else 0.0
        )

        display_avg = stats.avg_result
        display_icon = stats.icon
        if (
            item_kind == "container"
            and children_rated_count > 0
            and stats.ratings_count == 0
        ):
            display_avg = children_avg_result
            display_icon = get_rank_icon(children_avg_result)

        children_payload: list[ChildItemBrief] = []
        user_children_avg_result: float | None = None
        user_children_rated_count = 0
        if include_children_list and child_rows_for_item:
            for (
                c_id,
                c_title,
                c_desc,
                _p_id,
                pos,
                sub_id,
                cat_id,
                c_year,
                c_creator_id,
                c_created_by,
            ) in child_rows_for_item:
                c_stats = child_stats_map.get(c_id)
                u_res = user_child_ratings.get(c_id)
                c_creator_obj = (
                    creators_map.get(c_creator_id) if c_creator_id else None
                )
                c_creator_brief = (
                    CreatorBrief(
                        id=c_creator_obj.id,
                        name=c_creator_obj.name,
                        kind=c_creator_obj.kind,
                    )
                    if c_creator_obj is not None
                    else None
                )
                children_payload.append(
                    ChildItemBrief(
                        id=c_id,
                        title=c_title,
                        description=c_desc,
                        position=pos,
                        avg_result=c_stats.avg_result if c_stats else 0.0,
                        ratings_count=c_stats.ratings_count if c_stats else 0,
                        icon=c_stats.icon if c_stats else "dirt",
                        user_result=u_res,
                        subcategory_id=sub_id,
                        category_id=cat_id,
                        release_year=c_year,
                        creator=c_creator_brief,
                        created_by=c_created_by,
                    )
                )
            if current_user is not None:
                u_scores = [
                    user_child_ratings[c_id]
                    for c_id, *_ in child_rows_for_item
                    if c_id in user_child_ratings
                ]
                user_children_rated_count = len(u_scores)
                if user_children_rated_count > 0:
                    user_children_avg_result = round(
                        sum(u_scores) / user_children_rated_count, 2
                    )

        result.append(
            ItemOut(
                id=item.id,
                title=item.title,
                description=item.description,
                subcategory_id=item.subcategory_id,
                category_id=subcat.category_id if subcat is not None else None,
                subcategory_name=subcat.name if subcat is not None else None,
                category_name=cat.name if cat is not None else None,
                created_by=item.created_by,
                created_at=item.created_at,
                avg_result=display_avg,
                ratings_count=stats.ratings_count,
                avg_attributes=stats.avg_attributes,
                icon=display_icon,
                is_favorite=item.id in favorite_ids,
                season_badges=season_badges_map.get(item.id, []),
                photo=photo_to_out(item.photo),
                subcategory=subcat_brief,
                subgenres=[
                    SubcategoryBrief(
                        id=sg.id,
                        name=sg.name,
                        category_id=sg.category_id,
                    )
                    for sg in subgenres_by_item.get(item.id, [])
                    if sg.id != item.subcategory_id
                ],
                item_kind=item_kind,
                parent_id=parent_id,
                parent_title=parent_title,
                position=getattr(item, "position", None),
                children_count=children_count,
                children_avg_result=children_avg_result,
                children_rated_count=children_rated_count,
                user_children_avg_result=user_children_avg_result,
                user_children_rated_count=user_children_rated_count,
                release_year=getattr(item, "release_year", None),
                creator=creator_brief,
                meta=_parse_meta_json(getattr(item, "meta_json", None)),
                children=children_payload,
            )
        )
    return result


def build_rating_out(
    rating: Rating,
    likes_count: int = 0,
    dislikes_count: int = 0,
    user_reaction: int = 0,
    comments_count: int = 0,
) -> RatingOut:
    """Serialize a Rating ORM instance with its user brief, reactions, and rank icon."""
    return RatingOut(
        id=rating.id,
        item_id=rating.item_id,
        user_id=rating.user_id,
        description=rating.description,
        idea=_norm_score(rating.idea),
        quality=_norm_score(rating.quality),
        emotion=_norm_score(rating.emotion),
        structure=_norm_score(rating.structure),
        meaning=_norm_score(rating.meaning),
        re_experience=_norm_score(rating.re_experience),
        impression=_norm_score(rating.impression),
        result=round(float(rating.result), 2),
        raw_result=round(float(getattr(rating, "raw_result", 0.0) or 0.0), 2),
        penalty=round(float(getattr(rating, "penalty", 0.0) or 0.0), 2),
        icon=get_rank_icon(float(rating.result)),
        created_at=rating.created_at,
        updated_at=rating.updated_at,
        likes_count=likes_count,
        dislikes_count=dislikes_count,
        user_reaction=user_reaction,
        comments_count=comments_count,
        user=UserBrief(
            id=rating.user.id,
            username=rating.user.username,
            avatar_url=rating.user.avatar_url,
            avatar_frame=getattr(rating.user, "avatar_frame", "none") or "none",
            role=rating.user.role,
        ),
    )


def build_ratings_out_bulk(
    db: Session,
    ratings: Sequence[Rating],
    current_user: User | None = None,
) -> list[RatingOut]:
    """Serialize ratings in bulk with reaction counts and comment counts."""
    if not ratings:
        return []

    rating_ids = [r.id for r in ratings]
    likes_map: dict[str, int] = {}
    dislikes_map: dict[str, int] = {}
    user_react_map: dict[str, int] = {}
    comments_map: dict[str, int] = {}

    reactions = db.scalars(
        select(RatingReaction).where(RatingReaction.rating_id.in_(rating_ids))
    ).all()
    for react in reactions:
        if react.value == 1:
            likes_map[react.rating_id] = likes_map.get(react.rating_id, 0) + 1
        elif react.value == -1:
            dislikes_map[react.rating_id] = dislikes_map.get(react.rating_id, 0) + 1
        if current_user is not None and react.user_id == current_user.id:
            user_react_map[react.rating_id] = react.value

    comments = db.scalars(
        select(RatingComment)
        .join(User, RatingComment.user_id == User.id)
        .where(
            RatingComment.rating_id.in_(rating_ids),
            RatingComment.is_hidden.is_(False),
            User.is_shadowbanned.is_(False),
        )
    ).all()
    for c in comments:
        comments_map[c.rating_id] = comments_map.get(c.rating_id, 0) + 1

    return [
        build_rating_out(
            r,
            likes_count=likes_map.get(r.id, 0),
            dislikes_count=dislikes_map.get(r.id, 0),
            user_reaction=user_react_map.get(r.id, 0),
            comments_count=comments_map.get(r.id, 0),
        )
        for r in ratings
    ]


def build_profile_rating_out(rating: Rating) -> ProfileRatingOut:
    """Serialize a Rating ORM instance including brief item info for user profile."""
    item = rating.item
    item_brief = None
    if item is not None:
        subcat = item.subcategory
        item_brief = ItemBrief(
            id=item.id,
            title=item.title,
            subcategory_id=item.subcategory_id,
            category_id=subcat.category_id if subcat is not None else None,
            photo=photo_to_out(item.photo),
        )
    return ProfileRatingOut(
        id=rating.id,
        item_id=rating.item_id,
        user_id=rating.user_id,
        description=rating.description,
        idea=_norm_score(rating.idea),
        quality=_norm_score(rating.quality),
        emotion=_norm_score(rating.emotion),
        structure=_norm_score(rating.structure),
        meaning=_norm_score(rating.meaning),
        re_experience=_norm_score(rating.re_experience),
        impression=_norm_score(rating.impression),
        result=round(float(rating.result), 2),
        raw_result=round(float(getattr(rating, "raw_result", 0.0) or 0.0), 2),
        penalty=round(float(getattr(rating, "penalty", 0.0) or 0.0), 2),
        icon=get_rank_icon(float(rating.result)),
        created_at=rating.created_at,
        updated_at=rating.updated_at,
        user=UserBrief(
            id=rating.user.id,
            username=rating.user.username,
            avatar_url=rating.user.avatar_url,
            avatar_frame=getattr(rating.user, "avatar_frame", "none") or "none",
            role=rating.user.role,
        ),
        item=item_brief,
    )
