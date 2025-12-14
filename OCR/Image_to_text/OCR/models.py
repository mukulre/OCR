# models.py
from django.db import models

class ExcelFile(models.Model):
    name = models.CharField(max_length=255)  # File name
    file = models.FileField(upload_to='excel_files/')  # Uploads to media/excel_files/
    uploaded_at = models.DateTimeField(auto_now_add=True)  # Timestamp


class ExtractedData(models.Model):
    column1 = models.CharField(max_length=255)
    column2 = models.CharField(max_length=255)
    # Add more fields as needed

    def __str__(self):
        return f"{self.column1} - {self.column2}"
