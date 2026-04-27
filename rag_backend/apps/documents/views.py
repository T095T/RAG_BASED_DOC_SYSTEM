from django.shortcuts import render
from .models import *
from django.utils.text import slugify
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from cloudinary.uploader import upload
from .serializer import DocumentUploadSerializer
from .tasks import ingest_document

# Create your views here.

class DocumentUploadView(APIView):
    permission_classes = [IsAuthenticated]

   def post(self,request):
    serializer = DocumentUploadSerializer(data=request.data)
    if not serializer.is_valid()
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    
    file= serialzier.validated_data.get['file']

    #extractign file metadata
    filename = file.name
    file_size = file.size
    file_type = file.content_type

    #saving file on cloudinary
    document = Document.objects.create(
        user = reques.user,
        title = filename,
        file_url = file,
        file_type = file_type,
        file_size_bytes = file_size,
        status = "Processing",
    )
    task = ingest_document.delay(str(document.id))
    document.celery_task_id = task.id
    document.save()

    return Response({
        "message": "Document uploaded successfully",
        "document": {
            "id": document.id,
            "title": document.title,
            "status": document.status,
        }
    },status=status.HTTP_201_CREATED)


        