from __future__ import annotations

from django.db.models import QuerySet


def _parse_int(value: str | None):
    if value is None or str(value).strip() == "":
        return None
    try:
        return int(str(value).strip())
    except Exception:
        return None


def _parse_float(value: str | None):
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(str(value).strip())
    except Exception:
        return None


def apply_filters(qs: QuerySet, params) -> QuerySet:
    keyword = params.get("keyword")

    star_min = _parse_float(params.get("star_min"))
    star_max = _parse_float(params.get("star_max"))

    sold_min = _parse_int(params.get("sold_min"))
    sold_max = _parse_int(params.get("sold_max"))

    wish_min = _parse_int(params.get("wish_min"))
    wish_max = _parse_int(params.get("wish_max"))

    qty_min = _parse_int(params.get("qty_min"))
    qty_max = _parse_int(params.get("qty_max"))

    if keyword:
        qs = qs.filter(title__icontains=str(keyword).strip())

    if star_min is not None:
        qs = qs.filter(average_star__gte=star_min)
    if star_max is not None:
        qs = qs.filter(average_star__lte=star_max)

    if sold_min is not None:
        qs = qs.filter(sold_count__gte=sold_min)
    if sold_max is not None:
        qs = qs.filter(sold_count__lte=sold_max)

    if wish_min is not None:
        qs = qs.filter(wished_count__gte=wish_min)
    if wish_max is not None:
        qs = qs.filter(wished_count__lte=wish_max)

    if qty_min is not None:
        qs = qs.filter(quantity__gte=qty_min)
    if qty_max is not None:
        qs = qs.filter(quantity__lte=qty_max)

    return qs
