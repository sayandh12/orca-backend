from typing import Optional
from django.apps import apps
from django.conf import settings
from django.shortcuts import get_object_or_404

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import UploadedFile
from rest_framework.exceptions import ValidationError

from kyc.serializers import (
    KYCDocumentSerializer,
    KYCDocumentListSerializer,
    KYCDocumentUpdateSerializer,
)
from common.utils.hashids import decode_id

User = get_user_model()


class KYCDocumentService:

    @staticmethod
    def create_document_from_request(*, user, payload, files):
        """
        Create or update a KYC document using the user's reverse relationship.
        """
        data = payload.copy()
        if "document_file" in files:
            data["document_file"] = files["document_file"]

        # Use the related_name from your model to find an existing entry
        # This avoids importing KYCDocument directly in this file.
        existing_instance = user.kyc_documents.filter(
            document_type=data.get("document_type")
        ).first()

        # Pass the instance if it exists to trigger an update instead of a create
        serializer = KYCDocumentSerializer(
            instance=existing_instance,
            data=data,
            context={"request": payload.get("request")},
        )

        serializer.is_valid(raise_exception=True)
        serializer.save(user=user)

        return serializer.data


    @staticmethod
    def get_serialized_user_documents(*, user):
        """
        Return serialized list of user's KYC documents.
        """
        queryset = user.kyc_documents.all().order_by("-created_at")

        serializer = KYCDocumentListSerializer(
            queryset,
            many=True
        )
        return serializer.data


    @staticmethod
    def get_serialized_document(*, user, document_id: int) -> Optional[dict]:
        """
        Return serialized document if owned by user.
        """
        document = user.kyc_documents.filter(id=document_id).first()
        if not document:
            return None

        serializer = KYCDocumentSerializer(document)
        return serializer.data


    @staticmethod
    def update_document_from_request(
        *,
        user,
        document_id: int,
        payload,
        files,
    ):
        """
        Update an existing KYC document via serializer.
        """
        document = user.kyc_documents.filter(id=document_id).first()
        if not document:
            raise ValidationError("Document not found")

        data = payload.copy()
        if "document_file" in files:
            data["document_file"] = files["document_file"]

        serializer = KYCDocumentUpdateSerializer(
            document,
            data=data,
            partial=True,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return KYCDocumentSerializer(document).data


    @staticmethod
    def delete_document(*, user, document_id: int) -> bool:
        """
        Delete a user's KYC document safely.
        """
        document = user.kyc_documents.filter(id=document_id).first()
        if not document:
            return False

        document.delete()
        return True

    @staticmethod
    def get_verification_status(*, user) -> str:
        """
        Return the user's verification status.
        """
        return user.verification_status
    
    @staticmethod
    def get_serialized_user_documents_by_hash(*, user_hash: str = None, request_user=None):
        """
        Decodes the user hash and returns their serialized documents.
        If no hash is provided, it defaults to the request_user.
        """
        # 1. Determine the target user ID
        if user_hash:
            decoded_id = decode_id(user_hash)
            if decoded_id is None:
                raise ValidationError("Invalid User ID format")
            
            # 2. Dynamically get the User model
            User = apps.get_model(settings.AUTH_USER_MODEL, require_ready=False)
            target_user = get_object_or_404(User, pk=decoded_id)
        else:
            target_user = request_user

        if not target_user:
            raise ValidationError("User context is required.")

        # 3. Use the existing relationship to get documents
        documents = target_user.kyc_documents.all()
        serializer = KYCDocumentListSerializer(documents, many=True)
        return serializer.data