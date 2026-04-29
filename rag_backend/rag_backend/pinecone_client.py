from pinecone import Pinecone, ServerlessSpec
import os

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index= pc.Index(host=os.getenv("PINECONE_HOST"))




#...................create pinecone index with cmd...............
# pc.create_index(
#     name="rag-doc",
#     dimension=1536,
#     metric="cosine",
#     spec=ServerlessSpec(
#         cloud="aws",
#         region="us-east-1
#     )
# )