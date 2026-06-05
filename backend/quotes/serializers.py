from django.conf import settings
from rest_framework import serializers

from .models import QuoteRequest

ALLOWED_EXTENSIONS = {"pdf", "doc", "docx", "txt", "odt", "rtf"}


class QuoteRequestSerializer(serializers.ModelSerializer):
    # Exposed read-only so the frontend can show a friendly label and a
    # download link without a second request.
    service_type_display = serializers.CharField(
        source="get_service_type_display", read_only=True
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )

    class Meta:
        model = QuoteRequest
        fields = [
            "id",
            "full_name",
            "email",
            "company",
            "service_type",
            "service_type_display",
            "source_language",
            "target_language",
            "word_count",
            "deadline",
            "message",
            "document",
            "status",
            "status_display",
            "created_at",
        ]
        # status is staff-managed; the public form can never set it.
        read_only_fields = ["id", "status", "created_at"]

    def validate_document(self, file):
        if file is None:
            return file

        max_mb = settings.MAX_UPLOAD_SIZE_MB
        if file.size > max_mb * 1024 * 1024:
            raise serializers.ValidationError(
                f"File is too large ({file.size / 1_048_576:.1f} MB). "
                f"Maximum allowed is {max_mb} MB."
            )

        ext = file.name.rsplit(".", 1)[-1].lower() if "." in file.name else ""
        if ext not in ALLOWED_EXTENSIONS:
            raise serializers.ValidationError(
                f"Unsupported file type '.{ext}'. Allowed: "
                f"{', '.join(sorted(ALLOWED_EXTENSIONS))}."
            )
        return file

    def validate(self, attrs):
        source = (attrs.get("source_language") or "").strip().lower()
        target = (attrs.get("target_language") or "").strip().lower()
        if source and target and source == target:
            raise serializers.ValidationError(
                {"target_language": "Source and target languages must differ."}
            )

        # A request needs *something* to quote on: either a description or a file.
        if not attrs.get("message") and not attrs.get("document"):
            raise serializers.ValidationError(
                "Please describe the job or attach a document so we can quote it."
            )
        return attrs
