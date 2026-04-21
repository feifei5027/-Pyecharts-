from __future__ import annotations

import json

import numpy as np
from pyecharts import options as opts
from pyecharts.charts import Bar
from sklearn.linear_model import LinearRegression


def predict_trend_option(qs, *, top_n: int = 10, title: str = "销量预测（基于评分/收藏）"):
    rows = list(qs.values("title", "average_star", "wished_count", "quantity", "sold_count"))
    if len(rows) < 2:
        chart = Bar().set_global_opts(title_opts=opts.TitleOpts(title=title))
        return json.loads(chart.dump_options_with_quotes())

    X = []
    y = []
    titles = []
    for r in rows:
        titles.append(r["title"] or "")
        avg = float(r["average_star"] or 0.0)
        wish = float(r["wished_count"] or 0)
        qty = float(r["quantity"] or 0)
        sold = float(r["sold_count"] or 0)
        X.append([avg, np.log1p(wish), np.log1p(qty)])
        y.append(sold)

    X = np.array(X, dtype=float)
    y = np.array(y, dtype=float)

    model = LinearRegression()
    model.fit(X, y)
    pred = model.predict(X).tolist()

    items = list(zip(titles, y.tolist(), pred))
    items.sort(key=lambda t: float(t[2]), reverse=True)
    top_n = 10 if top_n <= 0 else min(int(top_n), 50)
    items = items[:top_n]

    x = [s if len(s) <= 14 else (s[:13] + "…") for s in [i[0] for i in items]]
    y_actual = [round(float(i[1]), 2) for i in items]
    y_pred = [round(float(i[2]), 2) for i in items]

    chart = (
        Bar()
        .add_xaxis(x)
        .add_yaxis("实际 soldCount", y_actual, label_opts=opts.LabelOpts(is_show=False))
        .add_yaxis("预测 soldCount", y_pred, label_opts=opts.LabelOpts(is_show=False))
    )
    chart.set_global_opts(
        title_opts=opts.TitleOpts(title=title),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        toolbox_opts=opts.ToolboxOpts(is_show=True),
        datazoom_opts=[opts.DataZoomOpts(type_="inside"), opts.DataZoomOpts(type_="slider")],
        xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=30)),
    )
    return json.loads(chart.dump_options_with_quotes())
