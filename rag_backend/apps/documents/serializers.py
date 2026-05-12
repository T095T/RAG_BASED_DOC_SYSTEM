from .models import *
from rest_framework import serializers

class DocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self,value):
        max_size = 5 * 1024 * 1024 #5mb is max file size
        
        if value.size > max_size:
            raise serializers.ValidationError("File is too large (max 5MB)")
        
        allowed_types = ['application/pdf']

        if value.content_type not in allowed_types:
            raise serializers.ValidationError("Only PDF files are allowed")
        
        return value

class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ["id","title","file_url","file_size_bytes","file_type","status","chunk_count","created_at"]