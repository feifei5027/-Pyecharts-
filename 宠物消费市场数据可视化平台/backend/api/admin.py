from django.contrib import admin

from .models import DashboardLayout, PetConsumption, UploadHistory


@admin.register(PetConsumption)
class PetConsumptionAdmin(admin.ModelAdmin):
    list_display = ("id", "category", "amount", "region", "date", "pet_type", "user_age", "created_at")
    list_filter = ("region", "category", "pet_type")
    search_fields = ("category", "region", "pet_type")


@admin.register(UploadHistory)
class UploadHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "file_name", "upload_time", "record_count")
    search_fields = ("file_name",)


@admin.register(DashboardLayout)
class DashboardLayoutAdmin(admin.ModelAdmin):
    list_display = ("id", "user_id", "created_at")
