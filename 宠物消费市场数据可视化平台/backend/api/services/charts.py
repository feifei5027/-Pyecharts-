from __future__ import annotations

import json
from collections import defaultdict

from django.db.models import Sum
from pyecharts import options as opts
from pyecharts.charts import Bar, Line, Pie


DEFAULT_PALETTE = [
    "#1677ff",
    "#36cfc9",
    "#722ed1",
    "#13c2c2",
    "#2f54eb",
    "#faad14",
    "#eb2f96",
    "#52c41a",
]


def _parse_palette(palette: str | None):
    if not palette:
        return DEFAULT_PALETTE
    items = [c.strip() for c in palette.split(",") if c.strip()]
    return items or DEFAULT_PALETTE


def _to_float(value: int | float | None):
    if value is None:
        return 0.0
    try:
        return float(value)
    except Exception:
        return 0.0


def _short_title(value: str, max_len: int = 16) -> str:
    s = "" if value is None else str(value).strip()
    if len(s) <= max_len:
        return s
    return s[: max_len - 1] + "…"


def dump_option(chart):
    return json.loads(chart.dump_options_with_quotes())


def empty_option(title: str):
    chart = Bar().set_global_opts(title_opts=opts.TitleOpts(title=title))
    return dump_option(chart)


def chart_region(qs, *, chart_type: str = "bar", title: str = "销量 Top 商品", palette: str | None = None):
    palette_list = _parse_palette(palette)
    rows = list(qs.values("title").annotate(total=Sum("sold_count")).order_by("-total")[:12])
    x = [_short_title(r["title"]) for r in rows]
    y = [_to_float(r["total"]) for r in rows]

    if chart_type == "line":
        c = (
            Line()
            .add_xaxis(x)
            .add_yaxis("soldCount", y, is_smooth=True, label_opts=opts.LabelOpts(is_show=False))
        )
    elif chart_type == "pie":
        c = Pie().add("", [list(z) for z in zip(x, y)], radius=["35%", "70%"])
    else:
        c = Bar().add_xaxis(x).add_yaxis("soldCount", y, label_opts=opts.LabelOpts(is_show=False))

    c.set_colors(palette_list)
    c.set_global_opts(
        title_opts=opts.TitleOpts(title=title),
        tooltip_opts=opts.TooltipOpts(trigger="axis" if chart_type != "pie" else "item"),
        toolbox_opts=opts.ToolboxOpts(is_show=True),
        datazoom_opts=[opts.DataZoomOpts(type_="inside"), opts.DataZoomOpts(type_="slider")],
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=30)),
    )
    return dump_option(c)


def chart_trend(qs, *, chart_type: str = "line", title: str = "收藏分档销量汇总", palette: str | None = None):
    palette_list = _parse_palette(palette)
    buckets = [
        ("0", 0, 0),
        ("1-9", 1, 9),
        ("10-49", 10, 49),
        ("50-99", 50, 99),
        ("100-499", 100, 499),
        ("500-999", 500, 999),
        ("1000+", 1000, 10**18),
    ]
    totals = defaultdict(float)
    rows = list(qs.values("wished_count", "sold_count"))
    for r in rows:
        w = int(r["wished_count"] or 0)
        s = float(r["sold_count"] or 0)
        for label, a, b in buckets:
            if a <= w <= b:
                totals[label] += s
                break
    x = [b[0] for b in buckets]
    y = [round(float(totals.get(label, 0.0)), 2) for label in x]

    if chart_type == "bar":
        c = Bar().add_xaxis(x).add_yaxis("soldCount", y, label_opts=opts.LabelOpts(is_show=False))
    else:
        c = (
            Line()
            .add_xaxis(x)
            .add_yaxis("soldCount", y, is_smooth=True, label_opts=opts.LabelOpts(is_show=False))
        )

    c.set_colors(palette_list)
    c.set_global_opts(
        title_opts=opts.TitleOpts(title=title),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        toolbox_opts=opts.ToolboxOpts(is_show=True),
        datazoom_opts=[opts.DataZoomOpts(type_="inside"), opts.DataZoomOpts(type_="slider")],
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=0)),
    )
    return dump_option(c)


def chart_category(qs, *, chart_type: str = "pie", title: str = "评分分布", palette: str | None = None):
    palette_list = _parse_palette(palette)
    buckets = [
        ("0", 0.0, 0.0),
        ("0-1", 0.0, 1.0),
        ("1-2", 1.0, 2.0),
        ("2-3", 2.0, 3.0),
        ("3-4", 3.0, 4.0),
        ("4-5", 4.0, 5.0),
        ("5", 5.0, 5.0),
    ]
    counts = defaultdict(int)
    rows = list(qs.values_list("average_star", flat=True))
    for v in rows:
        s = float(v or 0.0)
        if s == 0.0:
            counts["0"] += 1
            continue
        if s == 5.0:
            counts["5"] += 1
            continue
        for label, a, b in buckets:
            if label in ("0", "5"):
                continue
            if a < s <= b:
                counts[label] += 1
                break
    x = [b[0] for b in buckets if b[0] in counts or b[0] in ["0", "5", "4-5", "3-4", "2-3", "1-2", "0-1"]]
    x = ["0", "0-1", "1-2", "2-3", "3-4", "4-5", "5"]
    y = [float(counts.get(label, 0)) for label in x]
    data = [list(z) for z in zip(x, y)]

    if chart_type == "bar":
        c = Bar().add_xaxis(x).add_yaxis("商品数", y, label_opts=opts.LabelOpts(is_show=False))
        c.set_global_opts(xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=30)))
    else:
        c = Pie().add("", data, radius=["30%", "70%"])

    c.set_colors(palette_list)
    c.set_global_opts(
        title_opts=opts.TitleOpts(title=title),
        tooltip_opts=opts.TooltipOpts(trigger="item" if chart_type != "bar" else "axis"),
        toolbox_opts=opts.ToolboxOpts(is_show=True),
        legend_opts=opts.LegendOpts(orient="vertical", pos_left="2%", pos_top="middle"),
    )
    return dump_option(c)


def chart_pet_type(qs, *, chart_type: str = "pie", title: str = "收藏 Top 商品", palette: str | None = None):
    palette_list = _parse_palette(palette)
    rows = list(qs.values("title").annotate(total=Sum("wished_count")).order_by("-total")[:12])
    x = [_short_title(r["title"]) for r in rows]
    y = [_to_float(r["total"]) for r in rows]
    data = [list(z) for z in zip(x, y)]

    if chart_type == "bar":
        c = Bar().add_xaxis(x).add_yaxis("wishedCount", y, label_opts=opts.LabelOpts(is_show=False))
        c.set_global_opts(xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=30)))
    else:
        c = Pie().add("", data, radius=["30%", "70%"])

    c.set_colors(palette_list)
    c.set_global_opts(
        title_opts=opts.TitleOpts(title=title),
        tooltip_opts=opts.TooltipOpts(trigger="item" if chart_type != "bar" else "axis"),
        toolbox_opts=opts.ToolboxOpts(is_show=True),
        legend_opts=opts.LegendOpts(orient="vertical", pos_left="2%", pos_top="middle"),
    )
    return dump_option(c)


def chart_age_distribution(qs, *, chart_type: str = "bar", title: str = "quantity 分布", palette: str | None = None):
    palette_list = _parse_palette(palette)
    buckets = [
        ("0", 0, 0),
        ("1-99", 1, 99),
        ("100-999", 100, 999),
        ("1000-9999", 1000, 9999),
        ("10000-99999", 10000, 99999),
        ("100000+", 100000, 10**18),
    ]
    totals = defaultdict(int)
    rows = list(qs.values_list("quantity", flat=True))
    for v in rows:
        q = int(v or 0)
        for label, a, b in buckets:
            if a <= q <= b:
                totals[label] += 1
                break
    x = [b[0] for b in buckets]
    y = [int(totals.get(label, 0)) for label in x]

    if chart_type == "line":
        c = (
            Line()
            .add_xaxis(x)
            .add_yaxis("商品数", y, is_smooth=True, label_opts=opts.LabelOpts(is_show=False))
        )
    else:
        c = Bar().add_xaxis(x).add_yaxis("商品数", y, label_opts=opts.LabelOpts(is_show=False))

    c.set_colors(palette_list)
    c.set_global_opts(
        title_opts=opts.TitleOpts(title=title),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        toolbox_opts=opts.ToolboxOpts(is_show=True),
    )
    return dump_option(c)
