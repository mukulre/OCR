from django.urls import path
from .views import index, convert_image_to_text
from .views import download_and_save_excel
from .views import upload_excel_file ,list_excel_files

urlpatterns = [
    path('', index, name='index'),
    path('convert/', convert_image_to_text, name='convert_image_to_text'),
    path('download-excel/', download_and_save_excel, name='download_excel'),
    path('upload/', upload_excel_file, name='upload_excel')
]
