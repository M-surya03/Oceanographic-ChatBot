import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# Load environment variables
load_dotenv()

# Local embeddings
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Load FAISS vector database from local folder
faiss_index_folder = "faiss_index"

try:
    vector_store = FAISS.load_local(faiss_index_folder, embeddings, allow_dangerous_deserialization=True)
    print(f"✅ Successfully loaded FAISS index from '{faiss_index_folder}' folder")
except Exception as e:
    print(f"❌ Error loading FAISS index: {e}")
    print(f"Make sure the '{faiss_index_folder}' folder exists and contains a valid FAISS index.")
    exit()

# Create retriever
retriever = vector_store.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs={"k": 5, "score_threshold": 0.3},
)

# Sample query - try different queries:
# Mental health query (won't match ocean data):
# query = "I am so stressed out, I need some help with my mental health. What can I do?"

# Ocean data queries (should match your dataset):
query = "salinity measurements in Atlantic Ocean"
# query = "float data from Pacific Ocean"
# query = "temperature and oxygen measurements"

# Run retrieval
try:
    results = retriever.invoke(query)
except Exception as e:
    print(f"❌ Error during retrieval: {e}")
    exit()

# Print results
print(f"\nQuery: {query}")
if not results:
    print("No relevant documents found. Try re-ingesting or lowering threshold.")
else:
    print("\nRESULTS:")
    for res in results:
        print(f"* {res.page_content} [{res.metadata}]")