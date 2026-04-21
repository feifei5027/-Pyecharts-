from django.urls import path

from . import views


urlpatterns = [
    path("health", views.health),
    path("upload", views.upload_excel),
    path("data", views.data_list),
    path("meta", views.meta_options),
    path("chart/region", views.chart_region_view),
    path("chart/trend", views.chart_trend_view),
    path("chart/category", views.chart_category_view),
    path("chart/age", views.chart_age_view),
    path("chart/pet_type", views.chart_pet_type_view),
    path("export", views.export_view),
    path("history", views.history_list),
    path("history/<int:pk>", views.history_delete),
    path("predict", views.predict_view),
    path("layout", views.layout_view),
]
