from django.urls import path
from kyc.views import UploadKYCDocumentView,UserKYCDocumentsListView,KYCDocumentDeleteView

urlpatterns = [
    path('upload-kyc/', UploadKYCDocumentView.as_view(), name='upload-kyc'),
    path('user-kyc-list/', UserKYCDocumentsListView.as_view(), name='user-kyc-list'),
    path('kyc-delete/<str:pk>/', KYCDocumentDeleteView.as_view(), name='kyc-delete'),
]
