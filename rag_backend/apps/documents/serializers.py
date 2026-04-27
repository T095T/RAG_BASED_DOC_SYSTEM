from .models import *
from rest_framework improt serializer

class DocumentUploadSerializer(serializers.Serializer)
    file = serializer.FileField()

    def validate_file(self,value):
        max_size = 5*1024 #5mb is max file size
        
        if value.size > max_size:
            raise serializers.ValidationError("File is too large (max 5MB)")
        
        allowed_types = ['application/pdf']

        if value.content_type not in allowed_types:
            raise serializers.ValidationError("Only PDF files are allowed")
        
        return value