from django.contrib import admin

from .models import QuoteRequest


@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "service_type",
        "source_language",
        "target_language",
        "status",
        "created_at",
    )
    list_filter = ("status", "service_type", "created_at")
    search_fields = ("full_name", "email", "company", "message")
    list_editable = ("status",)
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"
