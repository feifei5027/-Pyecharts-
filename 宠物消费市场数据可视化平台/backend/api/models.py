from django.db import models


class PetConsumption(models.Model):
    category = models.CharField("消费品类", max_length=64)
    amount = models.DecimalField("消费金额", max_digits=12, decimal_places=2)
    region = models.CharField("地区", max_length=64)
    date = models.DateField("消费时间")
    pet_type = models.CharField("宠物类型", max_length=64)
    user_age = models.PositiveIntegerField("用户年龄")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        db_table = "pet_consumption"
        verbose_name = "宠物消费数据"
        verbose_name_plural = "宠物消费数据"
        indexes = [
            models.Index(fields=["region"]),
            models.Index(fields=["date"]),
            models.Index(fields=["category"]),
            models.Index(fields=["pet_type"]),
            models.Index(fields=["user_age"]),
        ]


class AliExpressPetSupply(models.Model):
    title = models.TextField("title")
    average_star = models.FloatField("averageStar", default=0.0)
    quantity = models.PositiveIntegerField("quantity", default=0)
    trade_amount = models.CharField("tradeAmount", max_length=64)
    sold_count = models.PositiveIntegerField("soldCount", default=0)
    wished_count = models.PositiveIntegerField("wishedCount", default=0)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        db_table = "aliexpress_pet_supply"
        verbose_name = "AliExpress 宠物用品数据"
        verbose_name_plural = "AliExpress 宠物用品数据"
        indexes = [
            models.Index(fields=["average_star"]),
            models.Index(fields=["sold_count"]),
            models.Index(fields=["wished_count"]),
            models.Index(fields=["quantity"]),
        ]


class UploadHistory(models.Model):
    file_name = models.CharField("文件名", max_length=255)
    upload_time = models.DateTimeField("上传时间", auto_now_add=True)
    record_count = models.PositiveIntegerField("记录数")

    class Meta:
        db_table = "upload_history"
        verbose_name = "导入历史"
        verbose_name_plural = "导入历史"


class DashboardLayout(models.Model):
    user_id = models.PositiveIntegerField("用户ID")
    layout_config = models.JSONField("布局配置")
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        db_table = "dashboard_layout"
        verbose_name = "看板布局"
        verbose_name_plural = "看板布局"
