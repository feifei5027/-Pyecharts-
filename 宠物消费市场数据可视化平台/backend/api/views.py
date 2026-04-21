from __future__ import annotations

from datetime import datetime

from django.db import transaction
from django.db.models import Max, Min
from django.http import HttpResponse
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework import status

from .models import AliExpressPetSupply, DashboardLayout, UploadHistory
from .serializers import (
    AliExpressPetSupplySerializer,
    DashboardLayoutSerializer,
    UploadHistorySerializer,
)
from .services.charts import (
    chart_age_distribution,
    chart_category,
    chart_pet_type,
    chart_region,
    chart_trend,
)
from .services.excel_import import iter_parsed_rows, parse_excel_to_dataframe, validate_and_clean
from .services.export import export_excel_bytes
from .services.filters import apply_filters
from .services.predict import predict_trend_option


@api_view(["GET"])
def health(request):
    return Response({"message": "服务运行正常"})


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def upload_excel(request):
    f = request.FILES.get("file")
    if not f:
        return Response({"message": "请上传 CSV 文件", "code": "NO_FILE"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        file_bytes = f.read()
        df = parse_excel_to_dataframe(f.name, file_bytes)
        cleaned = validate_and_clean(df)
    except Exception as e:
        return Response({"message": str(e), "code": "INVALID_EXCEL"}, status=status.HTTP_400_BAD_REQUEST)

    rows = list(iter_parsed_rows(cleaned))
    if not rows:
        return Response({"message": "文件中没有可导入的数据", "code": "EMPTY"}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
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
        h = UploadHistory.objects.create(file_name=f.name, record_count=len(objs))

    return Response(
        {
            "message": "导入成功",
            "record_count": len(rows),
            "history_id": h.id,
        }
    )


@api_view(["GET"])
def data_list(request):
    qs = AliExpressPetSupply.objects.all().order_by("-id")
    qs = apply_filters(qs, request.query_params)

    page = int(request.query_params.get("page", 1))
    page_size = int(request.query_params.get("page_size", 20))
    page = 1 if page <= 0 else page
    page_size = 20 if page_size <= 0 else min(page_size, 200)

    total = qs.count()
    start = (page - 1) * page_size
    end = start + page_size
    items = list(qs[start:end])

    return Response(
        {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": AliExpressPetSupplySerializer(items, many=True).data,
        }
    )


@api_view(["GET"])
def meta_options(request):
    qs = AliExpressPetSupply.objects.all()
    agg = qs.aggregate(
        star_min=Min("average_star"),
        star_max=Max("average_star"),
        sold_min=Min("sold_count"),
        sold_max=Max("sold_count"),
        wish_min=Min("wished_count"),
        wish_max=Max("wished_count"),
        qty_min=Min("quantity"),
        qty_max=Max("quantity"),
    )
    return Response(
        {
            "star_min": float(agg["star_min"] or 0.0),
            "star_max": float(agg["star_max"] or 0.0),
            "sold_min": int(agg["sold_min"] or 0),
            "sold_max": int(agg["sold_max"] or 0),
            "wish_min": int(agg["wish_min"] or 0),
            "wish_max": int(agg["wish_max"] or 0),
            "qty_min": int(agg["qty_min"] or 0),
            "qty_max": int(agg["qty_max"] or 0),
        }
    )


def _chart_common_params(request, default_title: str, default_type: str):
    title = request.query_params.get("title") or default_title
    chart_type = request.query_params.get("chart_type") or default_type
    palette = request.query_params.get("palette")
    return title, chart_type, palette


@api_view(["GET"])
def chart_region_view(request):
    qs = apply_filters(AliExpressPetSupply.objects.all(), request.query_params)
    title, chart_type, palette = _chart_common_params(request, "销量 Top 商品", "bar")
    return Response({"option": chart_region(qs, chart_type=chart_type, title=title, palette=palette)})


@api_view(["GET"])
def chart_trend_view(request):
    qs = apply_filters(AliExpressPetSupply.objects.all(), request.query_params)
    title, chart_type, palette = _chart_common_params(request, "收藏分档销量汇总", "bar")
    return Response({"option": chart_trend(qs, chart_type=chart_type, title=title, palette=palette)})


@api_view(["GET"])
def chart_category_view(request):
    qs = apply_filters(AliExpressPetSupply.objects.all(), request.query_params)
    title, chart_type, palette = _chart_common_params(request, "评分分布", "pie")
    return Response({"option": chart_category(qs, chart_type=chart_type, title=title, palette=palette)})


@api_view(["GET"])
def chart_age_view(request):
    qs = apply_filters(AliExpressPetSupply.objects.all(), request.query_params)
    title, chart_type, palette = _chart_common_params(request, "quantity 分布", "bar")
    return Response({"option": chart_age_distribution(qs, chart_type=chart_type, title=title, palette=palette)})


@api_view(["GET"])
def chart_pet_type_view(request):
    qs = apply_filters(AliExpressPetSupply.objects.all(), request.query_params)
    title, chart_type, palette = _chart_common_params(request, "收藏 Top 商品", "bar")
    return Response({"option": chart_pet_type(qs, chart_type=chart_type, title=title, palette=palette)})


@api_view(["GET"])
def export_view(request):
    qs = apply_filters(AliExpressPetSupply.objects.all().order_by("-id"), request.query_params)
    excel_bytes = export_excel_bytes(qs)
    filename = f"原始数据导出_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    resp = HttpResponse(
        excel_bytes,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    resp["Content-Disposition"] = f'attachment; filename="{filename}"'
    return resp


@api_view(["GET"])
def history_list(request):
    qs = UploadHistory.objects.all().order_by("-upload_time", "-id")
    return Response({"items": UploadHistorySerializer(qs, many=True).data})


@api_view(["DELETE"])
def history_delete(request, pk: int):
    deleted, _ = UploadHistory.objects.filter(id=pk).delete()
    if deleted:
        return Response({"message": "删除成功"})
    return Response({"message": "记录不存在"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
def predict_view(request):
    qs = apply_filters(AliExpressPetSupply.objects.all(), request.query_params)
    months = int(request.query_params.get("months", 10))
    if months in (3, 6, 12):
        months = {3: 10, 6: 20, 12: 50}.get(months, 10)
    months = 10 if months <= 0 else min(months, 50)
    title = request.query_params.get("title") or "销量预测（基于评分/收藏）"
    return Response({"option": predict_trend_option(qs, top_n=months, title=title)})


@api_view(["GET", "POST"])
def layout_view(request):
    user_id = int(request.query_params.get("user_id", 1))
    if request.method == "GET":
        row = DashboardLayout.objects.filter(user_id=user_id).order_by("-created_at", "-id").first()
        if not row:
            return Response({"user_id": user_id, "layout_config": None})
        return Response(DashboardLayoutSerializer(row).data)

    layout_config = request.data.get("layout_config")
    if layout_config is None:
        return Response({"message": "layout_config 不能为空"}, status=status.HTTP_400_BAD_REQUEST)
    row = DashboardLayout.objects.create(user_id=user_id, layout_config=layout_config)
    return Response(DashboardLayoutSerializer(row).data)
