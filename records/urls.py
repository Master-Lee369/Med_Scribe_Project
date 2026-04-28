from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register, name="register"),
    path("upload/", views.upload_record, name="upload_record"),
    path("record/<int:pk>/", views.record_detail, name="record_detail"),
    path("record/<int:pk>/edit/", views.edit_record, name="edit_record"),
    path("record/<int:pk>/approve/", views.approve_record, name="approve_record"),
    path("record/<int:pk>/pdf/", views.download_pdf, name="download_pdf"),
    path("record/<int:pk>/docx/", views.download_docx, name="download_docx"),
    path("vocabulary/", views.vocabulary_list, name="vocabulary_list"),
    path("vocabulary/add/", views.vocabulary_add, name="vocabulary_add"),
    path("logs/", views.logs, name="logs"),
]