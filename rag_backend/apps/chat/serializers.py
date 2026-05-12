from rest_framework import serializers
from .models import *


class QuerySerializer(serializers.Serializer):
    question = serializers.CharField(required=True)
    document_id = serializers.UUIDField(required=True)
    session_id = serializers.UUIDField(required=False, allow_null=True)



class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ["id", "role", "content", "citations", "created_at"]