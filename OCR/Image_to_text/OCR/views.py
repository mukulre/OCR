import easyocr
import pandas as pd
import os
import tempfile
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from collections import defaultdict
from django.views.decorators.csrf import csrf_exempt
from .models import ExtractedData  # Import your model

# Initialize EasyOCR Reader (set up for English)
reader = easyocr.Reader(['en'])

def index(request):
    return render(request, "index.html")

def extract_text_from_image(file_path):
    try:
        results = reader.readtext(file_path, detail=1)
        return results
    except Exception as e:
        raise RuntimeError(f"Error in extracting text: {e}")

def organize_as_table(results):
    rows = defaultdict(list)
    
    for result in results:
        text, bbox = result[1], result[0]
        x0, y0 = bbox[0][0], bbox[0][1]
        
        # Use heuristic to determine row and column
        row = int(y0 // 50)
        col = int(x0 // 100)
        
        rows[row].append((x0, text))
    
    sorted_rows = sorted(rows.items(), key=lambda item: item[0])
    table_data = []
    
    for _, columns in sorted_rows:
        sorted_columns = sorted(columns, key=lambda item: item[0])
        row_data = [text for _, text in sorted_columns]
        table_data.append(row_data)
    
    return table_data

def extract_table_from_image(file_path):
    results = extract_text_from_image(file_path)
    table_data = organize_as_table(results)
    return table_data

@csrf_exempt
def convert_image_to_text(request):
    if request.method == 'POST' and 'image' in request.FILES:
        uploaded_file = request.FILES['image']
        
        # Use tempfile to manage file paths
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(uploaded_file.read())
            file_path = temp_file.name
        
        try:
            # Extract and organize text from image
            table_data = extract_table_from_image(file_path)
            
            # Save data to the database
            save_data_to_database(table_data)
            
            # Create DataFrame from table data
            df = pd.DataFrame(table_data)
            
            # Create an Excel file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as temp_excel_file:
                excel_file_path = temp_excel_file.name
                df.to_excel(excel_file_path, index=False, header=False, engine='openpyxl')
            
            # Return the file for download
            with open(excel_file_path, 'rb') as excel_file:
                response = HttpResponse(excel_file.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                response['Content-Disposition'] = f'attachment; filename="extracted_text.xlsx"'
            
            return response
        except Exception as e:
            return JsonResponse({'error': f'Error processing file: {str(e)}'}, status=500)
        finally:
            # Clean up temporary files
            os.remove(file_path)
            if os.path.exists(excel_file_path):
                os.remove(excel_file_path)

    return JsonResponse({'error': 'No file uploaded'}, status=400)

# views.py
from django.http import HttpResponse
from .models import ExcelFile
import os
from django.conf import settings

def download_and_save_excel(request):
    # Path to your existing Excel file or generate one dynamically
    excel_file_path = os.path.join(settings.MEDIA_ROOT, 'your_excel_file.xlsx')
    
    # Saving the file metadata to the database
    file_name = 'your_excel_file.xlsx'
    excel_entry = ExcelFile(name=file_name)
    with open(excel_file_path, 'rb') as excel_file:
        excel_entry.file.save(file_name, excel_file)
    
    # Download the Excel file
    with open(excel_file_path, 'rb') as file:
        response = HttpResponse(file.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename={file_name}'
        return response
    
def upload_excel_file(request):
    if request.method == 'POST':
        form = ExcelFileForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()  # This saves the file to the database and uploads folder
            return redirect('upload_success')  # Redirect after a successful upload
        else:
            form = ExcelFileForm()

    return render(request, 'upload.html', {'form': form})

from .models import ExcelFile

def list_excel_files(request):
    files = ExcelFile.objects.all()  # Get all uploaded Excel files
    return render(request, 'list_files.html', {'files': files})

def save_data_to_database(table_data):
    for row in table_data:
        if len(row) >= 2:  # Ensure there are at least two columns of data
            ExtractedData.objects.create(
                column1=row[0],  # Adjust according to your DataFrame structure
                column2=row[1]   # Adjust according to your DataFrame structure
            )