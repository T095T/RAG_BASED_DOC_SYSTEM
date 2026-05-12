from django.shortcuts import render
from .models import *
from django.utils.text import slugify
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from cloudinary.uploader import upload
from .serializers import DocumentUploadSerializer,DocumentSerializer
from .tasks import ingest_document
import os
import cloudinary
import cloudinary.uploader
from rest_framework.permissions import IsAuthenticated

# Create your views here.

class DocumentUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self,request):
        serializer = DocumentUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    
        uploaded_file= serializer.validated_data.get('file')
        print(uploaded_file,flush=True)
        print(uploaded_file.name,flush=True)
        result = cloudinary.uploader.upload(
            uploaded_file,
            resource_type="auto",
            type = "upload",
            access_mode = "public"
        )
        file_url = result["secure_url"]

        # determine file type
        extension = os.path.splitext(uploaded_file.name)[1].lower()
        file_type = extension.replace(".", "")

        #extracting file metadata
        filename = uploaded_file.name
        file_size = uploaded_file.size

        #saving file on cloudinary
        document = Document.objects.create(
            user = request.user,
            title = filename,
            file_url = file_url,
            file_type = file_type,
            file_size_bytes = file_size,
            status = "PENDING",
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



class DocumentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        documents = Document.objects.filter(user=request.user).order_by('-created_at')
        serializer = DocumentSerializer(documents, many=True)
        return Response({
            "message": "Documents fetched successfully",
            "documents": serializer.data,
        }, status=status.HTTP_200_OK)


class DocumentDetailView(APIView):
    permission_classes = [IsAuthenticated] 

    def get(self,request,pk):
        try:
            document = Document.objects.get(id=pk)
        except Document.DoesNotExist:
            return Response({
                "message": "Document not found",
            }, status=status.HTTP_404_NOT_FOUND)
        serializer = DocumentSerializer(document)
        return Response({
            "message": "Document fetched successfully",
            "document": serializer.data,
        }, status=status.HTTP_200_OK)

        