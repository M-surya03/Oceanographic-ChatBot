# import os
# import pandas as pd
# import psycopg2
# from dotenv import load_dotenv
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_community.vectorstores import FAISS
# from langchain.schema import Document

# # Load environment variables
# load_dotenv()

# # Local embeddings
# embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# def load_from_postgres():
#     """Load data from PostgreSQL database"""
#     try:
#         # Database connection
#         conn = psycopg2.connect(
#             dbname="mydb",
#             user="postgres", 
#             password="thanuja29",
#             host="localhost",
#             port="5432"
#         )
        
#         # Query argo_profile table
#         query = """
#         SELECT 
#             PLATFORM_NUMBER,
#             CYCLE_NUMBER,
#             LATITUDE,
#             LONGITUDE,
#             PRES,
#             TEMP,
#             PSAL,
#             JULD,
#             DATA_MODE,
#             PROJECT_NAME,
#             DATA_CENTRE
#         FROM argo_profile
#         WHERE LATITUDE IS NOT NULL 
#           AND LONGITUDE IS NOT NULL
#           AND (TEMP IS NOT NULL OR PSAL IS NOT NULL OR PRES IS NOT NULL)
#         LIMIT 10000
#         """
        
#         print("Loading data from PostgreSQL...")
#         df = pd.read_sql_query(query, conn)
#         conn.close()
        
#         # Convert DataFrame to LangChain documents
#         documents = []
#         for index, row in df.iterrows():
#             # Create content string from row data
#             content_parts = []
#             for column, value in row.items():
#                 if pd.notna(value):
#                     content_parts.append(f"{column}: {value}")
            
#             content = "\n".join(content_parts)
#             metadata = {'source': 'postgres_db', 'row': index}
            
#             document = Document(page_content=content, metadata=metadata)
#             documents.append(document)
        
#         print(f"Successfully loaded {len(documents)} rows from PostgreSQL")
#         return documents
        
#     except Exception as e:
#         print(f"Error connecting to PostgreSQL: {e}")
#         raise e

# # Load data from PostgreSQL
# print("Connecting to PostgreSQL database...")
# all_documents = load_from_postgres()

# print(f"\nTotal loaded: {len(all_documents)} documents")

# # Debug: print first 2 documents
# print("\nFirst 2 document samples:")
# for i, doc in enumerate(all_documents[:2]):
#     print(f"Document {i+1}:")
#     print(doc.page_content[:200])
#     print("-" * 50)

# # Split documents into chunks
# text_splitter = RecursiveCharacterTextSplitter(
#     chunk_size=800,
#     chunk_overlap=400,
#     length_function=len,
#     is_separator_regex=False,
# )

# documents = text_splitter.split_documents(all_documents)
# print(f"\nAfter chunking: {len(documents)} chunks created")

# # Debug: print first 2 chunks
# print("\nFirst 2 chunks:")
# for i, chunk in enumerate(documents[:2]):
#     print(f"Chunk {i+1}:")
#     print(chunk.page_content[:200])
#     print("-" * 50)

# # Create FAISS vector store
# print("\nCreating FAISS vector store...")
# vector_store = FAISS.from_documents(documents, embeddings)

# # Save FAISS index locally
# faiss_index_folder = "faiss_index"
# os.makedirs(faiss_index_folder, exist_ok=True)
# vector_store.save_local(faiss_index_folder)

# print("✅ Documents ingested into FAISS successfully.")
# print(f"FAISS index saved to '{faiss_index_folder}' folder")

# print(f"\nTo load this index later, use:")
# print(f"vector_store = FAISS.load_local('{faiss_index_folder}', embeddings)")

import os
import pandas as pd
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.schema import Document

# Load environment variables
load_dotenv()

# Local embeddings
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def load_from_csv():
    """Load data from CSV file"""
    try:
        # Path to your CSV file
        csv_path = os.path.join("data", "argo_data.csv")
        
        # Check if file exists
        if not os.path.exists(csv_path):
            print(f"Error: File not found at {csv_path}")
            print("Please ensure the file exists in the 'data' folder")
            return []
        
        print(f"Loading data from {csv_path}...")
        
        # Load CSV with error handling for inconsistent columns
        df = pd.read_csv(
            csv_path,
            on_bad_lines='skip',  # Skip problematic lines
            engine='python'       # Use Python engine for better error handling
        )
        
        print(f"CSV loaded successfully with {len(df)} rows and {len(df.columns)} columns")
        print(f"Columns: {list(df.columns)[:10]}...")  # Print first 10 column names
        
        # Convert DataFrame to LangChain documents
        documents = []
        for index, row in df.iterrows():
            content_parts = []
            for column, value in row.items():
                if pd.notna(value):  # Only include non-null values
                    content_parts.append(f"{column}: {value}")
            
            if content_parts:  # Only add if there's content
                content = "\n".join(content_parts)
                metadata = {
                    'source': 'argo_data.csv',
                    'row': index
                }
                document = Document(page_content=content, metadata=metadata)
                documents.append(document)
        
        print(f"Successfully converted {len(documents)} rows to documents")
        return documents
        
    except Exception as e:
        print(f"Error loading CSV: {e}")
        print("\nTrying alternative loading method...")
        
        # Alternative method 1: Use C engine with error handling
        try:
            df = pd.read_csv(
                csv_path,
                on_bad_lines='skip',
                encoding='utf-8'
            )
            print(f"Loaded {len(df)} rows using C engine")
            
            documents = []
            for index, row in df.iterrows():
                content_parts = []
                for column, value in row.items():
                    if pd.notna(value):
                        content_parts.append(f"{column}: {value}")
                
                if content_parts:
                    content = "\n".join(content_parts)
                    metadata = {'source': 'argo_data.csv', 'row': index}
                    document = Document(page_content=content, metadata=metadata)
                    documents.append(document)
            
            print(f"Successfully converted {len(documents)} rows to documents")
            return documents
            
        except Exception as e2:
            print(f"C engine also failed: {e2}")
            print("\nTrying with no header...")
            
            # Alternative method 2: Load with no header
            try:
                df = pd.read_csv(
                    csv_path,
                    header=None,
                    on_bad_lines='skip',
                    engine='python'
                )
                print(f"Loaded {len(df)} rows without header")
                
                documents = []
                for index, row in df.iterrows():
                    content_parts = []
                    for col_idx, value in enumerate(row):
                        if pd.notna(value):
                            content_parts.append(f"Field_{col_idx}: {value}")
                    
                    if content_parts:
                        content = "\n".join(content_parts)
                        metadata = {'source': 'argo_data.csv', 'row': index}
                        document = Document(page_content=content, metadata=metadata)
                        documents.append(document)
                
                print(f"Successfully converted {len(documents)} rows to documents")
                return documents
                
            except Exception as e3:
                print(f"All methods failed: {e3}")
                return []


# Load data from CSV
print("Loading Argo data from CSV...")
all_documents = load_from_csv()

if not all_documents:
    print("No documents loaded. Exiting...")
    exit()

# Debug: print first 2 documents
print("\nFirst 2 documents:")
for i, doc in enumerate(all_documents[:2]):
    print(f"\nDocument {i+1}:")
    print(doc.page_content[:300])
    print("-" * 50)

# Split documents into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=400,
    length_function=len,
    is_separator_regex=False,
)

documents = text_splitter.split_documents(all_documents)
print(f"\nAfter chunking: {len(documents)} chunks created")

if documents:
    # Debug: print first 2 chunks
    print("\nFirst 2 chunks:")
    for i, chunk in enumerate(documents[:2]):
        print(f"Chunk {i+1}:")
        print(chunk.page_content[:200])
        print("-" * 50)

# Create FAISS vector store
print("\nCreating FAISS vector store...")
vector_store = FAISS.from_documents(documents, embeddings)

# Save FAISS index locally
faiss_index_folder = "faiss_index"
os.makedirs(faiss_index_folder, exist_ok=True)
vector_store.save_local(faiss_index_folder)

print("\n✅ Documents ingested into FAISS successfully.")
print(f"✅ FAISS index saved to '{faiss_index_folder}' folder")
print(f"✅ Total documents in index: {len(documents)}")

print(f"\nTo load this index later, use:")
print(f"vector_store = FAISS.load_local('{faiss_index_folder}', embeddings, allow_dangerous_deserialization=True)")
