#we write celery tasks here
from celery import shared_task
from django.utils import timezone
from .models import Document
import requests
import tempfile





@shared_task
def ingest_document(document_id):
    document=None
    temp_file=None
    try:
        document  =Document.objects.get(id=document_id)
        document.status = "PROCESSING"
        document.save()
        
    #downloading file
        response = requests.get(document.file_url)
        if response.status_code !=200:
            raise Exception("Failed to download file")

        temp_file = tempfile.NamedTemporaryFile(delete=False)
        temp_file.write(response.content)
        temp_file.flush()
        print(f"File saved at: {temp_file.name}")

        #time
        import time
        time.sleep(10)

        document.status = "READY"
        document.save()

    except Exception as e:
        document.status = "FAILED"
        document.error_message = str(e)
        document.save()
        return {"success":False}
    
    finally:
        #cleanup temp file
        if temp_file:
            temp_file.close()


        
