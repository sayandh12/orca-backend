from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

from kyc.services import KYCDocumentService
from common.utils.response import APIResponse
from common.utils.hashids import decode_id


class UploadKYCDocumentView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        try:
            data = KYCDocumentService.create_document_from_request(
                user=request.user,
                payload=request.data,
                files=request.FILES,
            )
            return APIResponse.created(
                message="KYC document uploaded",
                data=data
            )
        except Exception as e:
            return APIResponse.fail(
                message=str(e),
                http_status=status.HTTP_400_BAD_REQUEST
            )


class UserKYCDocumentsListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):
        # The service now handles the decoding and model lookup
        try:
            data = KYCDocumentService.get_serialized_user_documents_by_hash(
                user_hash=pk,
                request_user=request.user
            )
            return APIResponse.success(
                message="Documents retrieved",
                data=data
            )
        except Exception as e:
            return APIResponse.fail(
                message=str(e),
                http_status=status.HTTP_400_BAD_REQUEST
            )


class KYCDocumentDeleteView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]


    def delete(self, request, pk):
        # Decode the hashed ID from the URL back to an integer
        decoded_pk = decode_id(pk)
        if decoded_pk is None:
            return APIResponse.fail(message="Invalid document ID", http_status=status.HTTP_400_BAD_REQUEST)

        success = KYCDocumentService.delete_document(
            user=request.user,
            document_id=decoded_pk
        )
        if not success:
            return APIResponse.fail(
                message="Document not found",
                http_status=status.HTTP_404_NOT_FOUND
            )

        return APIResponse.success(
            message="Document deleted successfully"
        )