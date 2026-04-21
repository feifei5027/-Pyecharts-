from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import re
from typing import Iterable

import pandas as pd
import xlrd


REQUIRED_COLUMNS = {
    "title": "title",
    "average_star": "averageStar",
    "quantity": "quantity",
    "trade_amount": "tradeAmount",
    "wished_count": "wishedCount",
}

HEADER_ALIASES = {
    "title": "title",
    "averageStar": "average_star",
    "average_star": "average_star",
    "quantity": "quantity",
    "tradeAmount": "trade_amount",
    "trade_amount": "trade_amount",
    "wishedCount": "wished_count",
    "wished_count": "wished_count",
}


@dataclass
class ParsedRow:
    title: str
    average_star: float
    quantity: int
    trade_amount: str
    sold_count: int
    wished_count: int


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    rename_map = {}
    for col in df.columns:
        key = HEADER_ALIASES.get(col)
        if key:
            rename_map[col] = key
    df = df.rename(columns=rename_map)
    return df


def _parse_xls(file_bytes: bytes) -> pd.DataFrame:
    wb = xlrd.open_workbook(file_contents=file_bytes)
    sheet = wb.sheet_by_index(0)
    if sheet.nrows <= 1:
        return pd.DataFrame(columns=list(REQUIRED_COLUMNS.keys()))

    header = [str(sheet.cell_value(0, c)).strip() for c in range(sheet.ncols)]
    rows = []
    for r in range(1, sheet.nrows):
        row = {}
        for c, h in enumerate(header):
            row[h] = sheet.cell_value(r, c)
        rows.append(row)
    return pd.DataFrame(rows)


def _parse_xlsx(file_bytes: bytes) -> pd.DataFrame:
    return pd.read_excel(BytesIO(file_bytes), engine="openpyxl")


def _parse_csv(file_bytes: bytes) -> pd.DataFrame:
    bio = BytesIO(file_bytes)
    try:
        return pd.read_csv(bio, encoding="utf-8-sig")
    except Exception:
        bio.seek(0)
        return pd.read_csv(bio, encoding="gbk")


def parse_excel_to_dataframe(file_name: str, file_bytes: bytes) -> pd.DataFrame:
    lower = file_name.lower()
    if lower.endswith(".csv"):
        df = _parse_csv(file_bytes)
    elif lower.endswith(".xls"):
        df = _parse_xls(file_bytes)
    elif lower.endswith(".xlsx"):
        df = _parse_xlsx(file_bytes)
    else:
        raise ValueError("仅支持上传 .csv / .xls / .xlsx 文件")
    return _normalize_columns(df)


def _parse_sold_count(value) -> int:
    s = "" if value is None else str(value).strip()
    m = re.search(r"(\d[\d,]*)", s)
    if not m:
        return 0
    try:
        return int(m.group(1).replace(",", ""))
    except Exception:
        return 0


def validate_and_clean(df: pd.DataFrame) -> pd.DataFrame:
    missing = [v for k, v in REQUIRED_COLUMNS.items() if k not in df.columns]
    if missing:
        raise ValueError(f"文件缺少必要字段：{', '.join(missing)}")

    cleaned = df[list(REQUIRED_COLUMNS.keys())].copy()
    cleaned = cleaned.dropna(how="all")

    cleaned["title"] = cleaned["title"].astype(str).str.strip()
    cleaned["trade_amount"] = cleaned["trade_amount"].astype(str).str.strip()

    cleaned["average_star"] = pd.to_numeric(cleaned["average_star"], errors="coerce").fillna(0.0)
    cleaned["quantity"] = pd.to_numeric(cleaned["quantity"], errors="coerce").fillna(0)
    cleaned["wished_count"] = pd.to_numeric(cleaned["wished_count"], errors="coerce").fillna(0)
    cleaned["sold_count"] = cleaned["trade_amount"].apply(_parse_sold_count)

    errors: list[str] = []
    for idx, row in cleaned.iterrows():
        row_no = int(idx) + 2
        if not row.get("title"):
            errors.append(f"第 {row_no} 行：title 不能为空")
        if pd.isna(row.get("average_star")):
            errors.append(f"第 {row_no} 行：averageStar 必须为数字")
        if pd.isna(row.get("quantity")):
            errors.append(f"第 {row_no} 行：quantity 必须为数字")
        if row.get("trade_amount") is None or str(row.get("trade_amount")).strip() == "":
            errors.append(f"第 {row_no} 行：tradeAmount 不能为空")
        if pd.isna(row.get("wished_count")):
            errors.append(f"第 {row_no} 行：wishedCount 必须为数字")

    if errors:
        errors = errors[:20]
        raise ValueError("数据校验失败：\n" + "\n".join(errors))

    cleaned["average_star"] = cleaned["average_star"].astype(float)
    cleaned["quantity"] = cleaned["quantity"].astype(int)
    cleaned["wished_count"] = cleaned["wished_count"].astype(int)
    cleaned["sold_count"] = cleaned["sold_count"].astype(int)
    return cleaned


def iter_parsed_rows(df: pd.DataFrame) -> Iterable[ParsedRow]:
    for _, r in df.iterrows():
        yield ParsedRow(
            title=str(r["title"]).strip(),
            average_star=float(r["average_star"]),
            quantity=int(r["quantity"]),
            trade_amount=str(r["trade_amount"]).strip(),
            sold_count=int(r["sold_count"]),
            wished_count=int(r["wished_count"]),
        )
