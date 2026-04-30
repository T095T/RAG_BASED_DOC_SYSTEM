#we write celery tasks here
from celery import shared_task
from django.utils import timezone
from .models import Document
import requests
import tempfile
from langchain_text_splitters import RecursiveCharacterTextSplitter
import fitz
from docx import Document as DocxDocument

from openai import OpenAI 
import os
import logging

from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
logger = logging.getLogger(__name__)

from rag_backend.pinecone_client import index

@shared_task
def ingest_document(document_id):
    document=None
    temp_file=None
    try:
        #fetching document
        document  =Document.objects.get(id=document_id)
        document.status = "PROCESSING"
        document.error_message= None
        document.save()
        
    #downloading file
        response = requests.get(document.file_url, timeout=30)
        if response.status_code !=200:
            raise Exception(f"Download Failed {response.status_code}")

        temp_file = tempfile.NamedTemporaryFile(delete=False)
        temp_file.write(response.content)
        temp_file.flush()
        file_path = temp_file.name
        logger.info(f"File saved at: {file_path}")


    #parsing text
        text = "" 
        if document.file_type == "pdf":
            doc = fitz.open(file_path)
            for page in doc:
                text+=page.get_text()
            doc.close()
        
        elif document.file_type == "docx":
            doc = DocxDocument(file_path)
            for para in doc.paragraphs:
                text+=para.text + "\n"

        elif document.file_type == "txt":
            with open(file_path, "r",encoding="utf-8") as f:
                text = f.read()

        else:
            raise Exception("Unsupported file type")
        
        text = text.strip()

        if not text:
            raise Exception("No text found")

        logger.info(f"Successfully parsed {len(text)} characters")

        #Chunking data
        
        splitter  = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )
        chunks = splitter.split_text(text)

        chunk_data = []
        for i,chunk in enumerate(chunks):
            chunk_data.append({
                "text":chunk,
                "chunk_index":i,
                "document_id": str(document.id),
                "user_id": str(document.user_id)                
            })
        logger.info(f"Total chunks created {len(chunk_data)}")


        #embeddings
        # ------------------ Step 5 ------------------
        embeddings = []
        batch_size = 100

        for i in range(0, len(chunk_data), batch_size):
            batch = chunk_data[i:i + batch_size]
            texts = [item["text"] for item in batch]

            vectors = model.encode(texts)

            for j, vec in enumerate(vectors):
                embeddings.append({
                "id": f"{batch[j]['document_id']}_{batch[j]['chunk_index']}",
                "values": vec.tolist(),  # IMPORTANT
                "metadata": {
                    "text": batch[j]["text"],
                    "document_id": batch[j]["document_id"],
                    "user_id": batch[j]["user_id"],
                    "chunk_index": batch[j]["chunk_index"]
                }
            })

        logger.info(f"Total embeddings generated: {len(embeddings)}")


        #pinecone upsert
        batch_size=100
        for i in range(0,len(embeddings),batch_size):
            batch = embeddings[i:i+batch_size]
            index.upsert(vectors=batch,
            namespace = str(document.user_id))
            
            logger.info(f"Upserted {len(embeddings)} vectors to Pinecone")


        
        document.status = "READY"
        document.chunk_count = len(chunk_data)
        document.save()

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        if document:
            document.status = "FAILED"
            document.error_message = str(e)
            document.save()
        return {"success":False}
    
    finally:
        #cleanup temp file
        if temp_file:
            temp_file.close()


        
