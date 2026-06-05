from django.db import models


class QuoteRequest(models.Model):
    """A quote/order request submitted from the public website form.

    A document upload is optional: some clients paste their text or describe
    the job in the message, others attach the source file for a word count.
    """

    class ServiceType(models.TextChoices):
        TRANSLATION = "translation", "Standard translation"
        CERTIFIED = "certified", "Certified translation"
        LOCALIZATION = "localization", "Website / software localization"
        PROOFREADING = "proofreading", "Proofreading & editing"
        INTERPRETING = "interpreting", "Interpreting"

    class Status(models.TextChoices):
        NEW = "new", "New"
        REVIEWING = "reviewing", "Reviewing"
        QUOTED = "quoted", "Quote sent"
        WON = "won", "Won"
        CLOSED = "closed", "Closed"

    # Contact
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    company = models.CharField(max_length=120, blank=True)

    # Job
    service_type = models.CharField(
        max_length=20, choices=ServiceType.choices, default=ServiceType.TRANSLATION
    )
    source_language = models.CharField(max_length=60)
    target_language = models.CharField(max_length=60)
    word_count = models.PositiveIntegerField(
        null=True, blank=True, help_text="Approximate, if known."
    )
    deadline = models.DateField(null=True, blank=True)
    message = models.TextField(blank=True)
    document = models.FileField(upload_to="quote_documents/%Y/%m/", blank=True, null=True)

    # Internal workflow (managed by staff, not the public form)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.NEW
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.full_name} — {self.source_language}→{self.target_language} ({self.get_status_display()})"
