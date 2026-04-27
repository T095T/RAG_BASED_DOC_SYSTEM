from django.db import models
import uuid
from apps.accounts.models import CustomUser


# Create your models here.
class Document(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='documents')
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='documents/')
    file_url = models.URLField(db_coumn = 'file_url', verbose_name=_("File URL"))
    file_type = models.CharField(max_length=50)
    file_size_bytes = models.IntegerField()

    status = models.CharField(max_length=20,choices=[("Pending","Pending"),("Processing","Processing"),("Completed","Completed"),("Failed","Failed")],default="Pending")
    chunk_count = models.IntegerField(default=0)

    celery_task_id = models.CharField(max_length=255,blank=True,null=True)
    error_message = models.CharField(max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    

    def __str__(self):
        return f"{self.title} - {self.status}"

    class Meta:
        db_table = "documents"    
        verbose_name = "document"
        verbose_name_plural = "documents"
        ordering = ["-created_at"]
        
