from rest_framework import serializers

from .models import AliExpressPetSupply, DashboardLayout, PetConsumption, UploadHistory


class PetConsumptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetConsumption
        fields = ["id", "category", "amount", "region", "date", "pet_type", "user_age", "created_at"]


class AliExpressPetSupplySerializer(serializers.ModelSerializer):
    class Meta:
        model = AliExpressPetSupply
        fields = [
            "id",
            "title",
            "average_star",
            "quantity",
            "trade_amount",
            "sold_count",
            "wished_count",
            "created_at",
        ]


class UploadHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = UploadHistory
        fields = ["id", "file_name", "upload_time", "record_count"]


class DashboardLayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardLayout
        fields = ["id", "user_id", "layout_config", "created_at"]
