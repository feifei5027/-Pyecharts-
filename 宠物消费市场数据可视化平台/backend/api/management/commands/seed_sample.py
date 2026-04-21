from __future__ import annotations

from pathlib import Path

import pandas as pd
from django.core.management.base import BaseCommand
from django.db import transaction

from api.models import AliExpressPetSupply, UploadHistory
from api.services.excel_import import _normalize_columns, iter_parsed_rows, validate_and_clean


class Command(BaseCommand):
    help = "导入示例数据（CSV）到数据库"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            default=str(Path(__file__).resolve().parents[4] / "aliexpress_pet_supplies.csv"),
            help="示例 CSV 路径",
        )

    def handle(self, *args, **options):
        path = Path(options["file"])
        if not path.exists():
            self.stderr.write(f"文件不存在：{path}")
            return

        df = pd.read_csv(path)
        df = _normalize_columns(df)
        cleaned = validate_and_clean(df)
        rows = list(iter_parsed_rows(cleaned))
        if not rows:
            self.stderr.write("没有可导入的数据")
            return

        with transaction.atomic():
            AliExpressPetSupply.objects.all().delete()
            objs = [
                AliExpressPetSupply(
                    title=r.title,
                    average_star=r.average_star,
                    quantity=r.quantity,
                    trade_amount=r.trade_amount,
                    sold_count=r.sold_count,
                    wished_count=r.wished_count,
                )
                for r in rows
            ]
            AliExpressPetSupply.objects.bulk_create(objs, batch_size=1000)
            UploadHistory.objects.create(file_name=str(path.name), record_count=len(objs))

        self.stdout.write(f"导入完成：{len(objs)} 条")
