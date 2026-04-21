from __future__ import annotations

from pathlib import Path

import pandas as pd
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "生成可直接上传的示例 Excel 文件（.xls/.xlsx）"

    def add_arguments(self, parser):
        parser.add_argument(
            "--csv",
            default=str(Path(__file__).resolve().parents[4] / "db" / "sample_data.csv"),
            help="示例 CSV 路径",
        )
        parser.add_argument(
            "--out-dir",
            default=str(Path(__file__).resolve().parents[4] / "db"),
            help="输出目录",
        )

    def handle(self, *args, **options):
        csv_path = Path(options["csv"])
        out_dir = Path(options["out_dir"])
        out_dir.mkdir(parents=True, exist_ok=True)

        if not csv_path.exists():
            self.stderr.write(f"CSV 不存在：{csv_path}")
            return

        df = pd.read_csv(csv_path)
        xls_path = out_dir / "sample_data.xls"
        xlsx_path = out_dir / "sample_data.xlsx"

        with pd.ExcelWriter(xls_path, engine="xlwt") as writer:
            df.to_excel(writer, index=False, sheet_name="示例数据")

        with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="示例数据")

        self.stdout.write(f"已生成：{xls_path}")
        self.stdout.write(f"已生成：{xlsx_path}")
