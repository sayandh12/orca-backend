from django.core.exceptions import ValidationError
import re
from rest_framework import serializers
from common.utils.hashids import encode_id
from kyc.models import KYCDocument



class KYCDocumentSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    """
    Main serializer for KYCDocument.
    Handles creation and update of PAN / Aadhaar documents.
    """
    class Meta:
        model = KYCDocument
        fields = [
            'id',
            'document_type',
            'document_number',
            'document_file',
            'rejection_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'rejection_reason',
            'created_at',
            'updated_at',
        ]
        extra_kwargs = {
            'document_file': {'required': True},
        }
    
    def get_id(self, obj):
        return encode_id(obj.pk)

    def validate_document_type(self, value):
        """Ensure document_type is one of the allowed choices"""
        if value not in dict(KYCDocument.DOCUMENT_TYPE_CHOICES):
            raise serializers.ValidationError("Invalid document type.")
        return value

    def validate_document_number(self, value):
        """
        Basic format validation for PAN and Aadhaar.
        This is kept simple – more thorough checks should happen in views or services.
        """
        document_type = self.initial_data.get('document_type') or (
            self.instance.document_type if self.instance else None
        )

        if not document_type:
            raise serializers.ValidationError("Document type is required to validate number.")

        if document_type == "pan":
            # PAN: 5 letters + 4 numbers + 1 letter (ABCDE1234F)

            if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', value.upper()):
                raise serializers.ValidationError("Invalid PAN format. Expected: ABCDE1234F")
            
        elif document_type == "aadhaar":
            # Aadhaar: usually 12 digits, but we allow masked versions or last 4 digits
            # Adjust this rule based on what you actually store

            if not re.match(r'^\d{4}$|^\d{12}$|^\d{4}\s?\d{4}\s?\d{4}$', value):
                raise serializers.ValidationError(
                    "Invalid Aadhaar number format. Use 12 digits or last 4 digits."
                )
        return value

    def validate(self, data):
        """
        Cross-field validation.
        """
        document_type = data.get('document_type')
        document_number = data.get('document_number')

        if not document_number:
            raise serializers.ValidationError({"document_number": "This field is required."})

        return data
    
    


class KYCDocumentListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing user's KYC documents.
    Hides sensitive document_number for privacy.
    """
    id = serializers.SerializerMethodField()
    document_number_masked = serializers.SerializerMethodField()

    class Meta:
        model = KYCDocument
        fields = [
            'id',
            'document_type',
            'document_number_masked',
            'document_file',
            'rejection_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields

    def get_id(self, obj):
        return encode_id(obj.pk)

    def get_document_number_masked(self, obj):
        """Return masked version of document number for display"""
        if obj.document_type == "pan" and obj.document_number:
            # Show first 2 + last 2 characters: AB****4F
            if len(obj.document_number) == 10:
                return f"{obj.document_number[:2]}{'*' * 6}{obj.document_number[-2:]}"
        elif obj.document_type == "aadhaar" and obj.document_number:
            # Show only last 4 digits for Aadhaar
            return f"XXXX XXXX {obj.document_number[-4:]}"
        return "N/A"


class KYCDocumentUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating existing KYC documents.
    Typically used by admin or during review process.
    Allows setting rejection_reason.
    """
    class Meta:
        model = KYCDocument
        fields = [
            'document_file',        # allow re-upload
            'rejection_reason',
        ]
        extra_kwargs = {
            'document_file': {'required': False},
            'rejection_reason': {'required': False},
        }