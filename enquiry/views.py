from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAdminUser
from common.utils.response import APIResponse
from enquiry.models import Enquiry
from enquiry.serializers import EnquirySerializer
from common.utils.hashids import decode_id
from authentication.authentication import SafeJWTAuthentication
from rest_framework.decorators import authentication_classes


@authentication_classes([SafeJWTAuthentication])
class EnquiryListCreateAPIView(APIView):
    """
    GET: List all enquiries (Admin only)
    POST: Create new enquiry (Public)
    """
    
    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAdminUser()]
        return [AllowAny()]
    
    def get(self, request):
        """List all enquiries for admin"""
        enquiries = Enquiry.objects.all().order_by('-created_at')
        serializer = EnquirySerializer(enquiries, many=True)
        return APIResponse.success(
            message="Enquiries fetched successfully",
            data=serializer.data
        )
    
    def post(self, request):
        """Create new enquiry"""
        serializer = EnquirySerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            return APIResponse.created(
                message="Enquiry submitted successfully. We'll get back to you soon!",
                data=serializer.data
            )
        
        return APIResponse.validation_error(serializer.errors)


class EnquiryDetailAPIView(APIView):
    """
    GET: Retrieve single enquiry
    DELETE: Delete enquiry
    (Admin only)
    """
    permission_classes = [IsAdminUser]
    
    def get(self, request, enquiry_hash):
        """Get single enquiry"""
        enquiry_id = decode_id(enquiry_hash)
        if not enquiry_id:
            return APIResponse.not_found("Invalid enquiry id")
        try:
            enquiry = Enquiry.objects.get(pk=enquiry_id)
            serializer = EnquirySerializer(enquiry)
            return APIResponse.success(
                message="Enquiry fetched successfully",
                data=serializer.data
            )
        except Enquiry.DoesNotExist:
            return APIResponse.not_found("Enquiry not found")
    
    def delete(self, request, enquiry_hash):
        """Delete enquiry"""
        enquiry_id = decode_id(enquiry_hash)
        if not enquiry_id:
            return APIResponse.not_found("Invalid enquiry id")
        try:
            enquiry = Enquiry.objects.get(pk=enquiry_id)
            enquiry.delete()
            return APIResponse.success(
                message="Enquiry deleted successfully",
                data={}
            )
        except Enquiry.DoesNotExist:
            return APIResponse.not_found("Enquiry not found")
