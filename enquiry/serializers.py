from rest_framework import serializers
from enquiry.models import Enquiry
from common.utils.hashids import encode_id
    

class EnquirySerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()

    class Meta:
        model = Enquiry
        fields = (
            'id',
            'name',
            'email',
            'phone',
            'message',
            'enquiry_type',
            'status',
            'created_at',
        )
        read_only_fields = ('id', 'created_at')

    def get_id(self, obj):
        return encode_id(obj.id)
