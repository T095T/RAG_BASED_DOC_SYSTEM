from django.db import models
import uuid
from apps.accounts.models import CustomUser
from apps.documents.models import Document

# Create your models here.
# one for chat session and oter for chat message


class ChatSession(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="chat_sessions")
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chat_sessions")
    title = models.CharField(max_length=100,blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email}'s chat session {self.title}"



class ChatMessage(models.Model):
    ROLE_CHOICES = (("USER","User"),
                     ("ASSISTANT","Assistant"))
    
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    citations = models.JSONField(default=list,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.role}: {self.session.id}"