from django.urls import path
from enquiry.views import EnquiryListCreateAPIView, EnquiryDetailAPIView

urlpatterns = [
    path('enquirylistcreate/', EnquiryListCreateAPIView.as_view(), name='enquiry-list-create'),
    path('enquirydetail/<str:enquiry_hash>/', EnquiryDetailAPIView.as_view(), name='enquiry-detail'),
]