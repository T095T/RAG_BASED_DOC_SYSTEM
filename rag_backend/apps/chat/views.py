from groq import Groq
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
import os
from sentence_transformers import SentenceTransformer

from apps.documents.models import Document

from rag_backend.pinecone_client import index

from .models import ChatSession, ChatMessage
from .serializers import *

# Create your views here.
model = SentenceTransformer('all-MiniLM-L6-v2')
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class QueryView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self,request):
        serializer = QuerySerializer(data = request.data)
        if not serializer.is_valid():
            return Response(serializer.errors,status = status.HTTP_400_BAD_REQUEST)

        question = serializer.validated_data["question"]
        document_id = serializer.validated_data["document_id"]
        session_id = serializer.validated_data.get("session_id")

        try:
            document = Document.objects.get(id = document_id,
                                            user = request.user)
        except Document.DoesNotExist:
            return Response({
                "message": "Document not found",
            }, status=status.HTTP_404_NOT_FOUND)

        # create session if not exists
        if session_id:
            try:
                session = ChatSession.objects.get(id = session_id, user = request.user)
            except ChatSession.DoesNotExist:
                return Response({
                    "message": "Session not found",
                }, status=status.HTTP_404_NOT_FOUND)
        else:
            session = ChatSession.objects.create(
                user = request.user,
                document = document,
                title = question[:30]
            )

        #saving user message
        ChatMessage.objects.create(
            session = session,
            role = "USER",
            content = question
        )

        #query embeddings
        query_embedding = model.encode(question).tolist()

        #pinecone retrieval
        results = index.query(
            vector=query_embedding,
            top_k=5,
            namespace=str(request.user.id),
            filter={
                "document_id": str(document_id)
            },
            include_metadata=True
        )

        context_chunks = []

        citations = []

        for match in results["matches"]:

            metadata = match["metadata"]

            context_chunks.append(
                metadata["text"]
            )

            citations.append({
                "chunk_index": metadata["chunk_index"],
                "score": match["score"]
            })

        context = "\n\n".join(context_chunks)

        # build prompt
        prompt = f"""
            You are a helpful AI assistant.

            Answer ONLY using the provided context.

            If the answer is not present in context,
            say:
            "I could not find that in the document."

            Context:
            {context}

            Question:
            {question}
        """

        # calling groq
        completion = groq_client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        answer = completion.choices[0].message.content

        # save assistant reply
        ChatMessage.objects.create(
            session=session,
            role="ASSISTANT",
            content=answer,
            citations=citations
        )

        return Response({
            "session_id": session.id,
            "question": question,
            "answer": answer,
            "citations": citations
        })