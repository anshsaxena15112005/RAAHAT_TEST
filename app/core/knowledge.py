import os
import PyPDF2
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

DEFAULT_FAISS_PATH = "faiss_index"

def extract_text(file_path):
    print(f"Reading:{file_path}...")
    raw=''
    try:
        with open(file_path,'rb') as f:
            reader=PyPDF2.PdfReader(f)
            for page in reader.pages:
                extract=page.extract_text()
                if extract:
                    raw+=extract+"\n"
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
    return raw

def load_all_pdfs_from_folder(folder_path="data"):
    print(f"Scanning folder: {folder_path}...")
    combined_text = ""
    if not os.path.exists(folder_path):
        print(f"❌ folder {folder_path} not found.")
        return ""
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)
            combined_text += extract_text(file_path) + "\n"
    return combined_text

def split_chunks(raw):
    print("Chopping text into chunks...")
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len
    )
    chunks=splitter.split_text(raw)
    return chunks

def create_vector_store(chunks, path=DEFAULT_FAISS_PATH):
    print("🧠 Converting text into math (Vectorizing)... this might take a minute.")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vector_store = FAISS.from_texts(chunks, embeddings, distance_strategy="COSINE")
    vector_store.save_local(path)
    print(f"Vector Vault permanently saved to disk at {path}!")
    return vector_store

def load_vector_store(path=DEFAULT_FAISS_PATH):
    print(f"Loading existing Vector Vault from disk at {path}...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return FAISS.load_local(
        path, 
        embeddings, 
        allow_dangerous_deserialization=True,
        distance_strategy="COSINE" 
    )

def search_knowledge(query, vector_store, k=5, threshold=0.4):
    """
    Search with a strict threshold.
    lower score = higher similarity. 
    Matches above threshold are ignored.
    """
    results = vector_store.similarity_search_with_score(query, k=k)
    context_chunks = []
    
    for doc, score in results:
        source = doc.metadata.get("source", "Unknown Manual")
        
        if score <= threshold:
            formatted_chunk = f"[Source: {source}]\n{doc.page_content}"
            context_chunks.append(formatted_chunk)
            print(f"✅ VALID MATCH: {source} (Score: {score:.4f})")
        else:
            print(f"❌ REJECTED: {source} (Score: {score:.4f} is too weak)")

    return context_chunks

if __name__ == "__main__":
    folder = "data" 
    
    if os.path.exists(folder):
        print(f"🚀 Starting Full Ingestion from: {folder}")
        all_documents = []
        for filename in os.listdir(folder):
            if filename.lower().endswith(".pdf"):
                path_file = os.path.join(folder, filename)
                text = extract_text(path_file)
                if text.strip():
                    doc = Document(page_content=text, metadata={"source": filename})
                    all_documents.append(doc)
                else:
                    print(f"⚠️ Warning: {filename} is empty or unreadable.")
        
        if not all_documents:
            print("❌ No valid text found in any PDFs. Check your data folder!")
        else:
            print(f"Chopping {len(all_documents)} documents into chunks...")
            splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)
            final_chunks = splitter.split_documents(all_documents)
            
            print(f"🧠 Vectorizing {len(final_chunks)} chunks... (Wait for the Potato to finish)")
            embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
            vector_db = FAISS.from_documents(final_chunks, embeddings, distance_strategy="COSINE")
            
            vector_db.save_local(DEFAULT_FAISS_PATH)
            print("✅ Full Vector Vault created and saved to 'faiss_index'!")
            
            user_question = "What are cognitive distortions?"
            results = search_knowledge(user_question, vector_db)
            
            print("\n--- 🎯 TOP SEARCH RESULT ---")
            if results:
                print(results[0])
            print("---------------------------")
    else:
        print(f"❌ Error: Folder {folder} not found.")