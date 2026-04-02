from django.db import models
from django.conf import settings


class KYCDocument(models.Model):

    DOCUMENT_TYPE_CHOICES = [
        ("pan", "PAN"),
        ("aadhaar", "Aadhaar"),
    ]


    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="kyc_documents"
    )

    # PAN / Aadhaar
    document_type = models.CharField(
        max_length=20,
        choices=DOCUMENT_TYPE_CHOICES
    )

    # PAN number or Aadhaar reference (hashed/masked)
    document_number = models.CharField(
        max_length=255
    )

    document_file = models.FileField(
        upload_to="kyc/documents/"
    )


    rejection_reason = models.TextField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Enforces one PAN and one Aadhaar per user
        unique_together = ('user', 'document_type')


    def __str__(self):
        return f"{self.user.email} | {self.document_type}"
