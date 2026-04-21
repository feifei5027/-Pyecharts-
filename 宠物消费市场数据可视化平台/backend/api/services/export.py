from __future__ import annotations

from io import BytesIO

import pandas as pd


def export_excel_bytes(rows) -> bytes:
    data = []
    for r in rows:
        data.append(
            {
                "title": r.title,
                "averageStar": float(r.average_star),
                "quantity": int(r.quantity),
                "tradeAmount": r.trade_amount,
                "soldCount": int(r.sold_count),
                "wishedCount": int(r.wished_count),
                "createdAt": r.created_at.isoformat() if getattr(r, "created_at", None) else "",
            }
        )
    df = pd.DataFrame(data)
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="原始数据")
    return buf.getvalue()
