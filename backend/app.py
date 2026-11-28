
# Import necessary libraries
from flask import Flask, request, jsonify
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI

import os
import sys


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

EMBED_MODEL = "HarishMaths/Hotel-Policy-Embedding"
VECTORSTORE_PATH = "faiss_index"

# Gemini generation settings
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
TEMPERATURE = 0.2
TOP_P = 0.9
MAX_TOKENS = 1024

# API key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY is not configured in the environment."
    )


# ---------------------------------------------------------
# Initialize the Flask application
# ---------------------------------------------------------

rag_api = Flask("AuroraStay API")


# ---------------------------------------------------------
# Import RAG utility functions
# ---------------------------------------------------------

# Ensure backend_files is available for imports
sys.path.insert(
    0,
    os.path.dirname(os.path.abspath(__file__))
)

from rag_utils import retrieve, rag


# ---------------------------------------------------------
# Initialize the Gemini model
# ---------------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    temperature=TEMPERATURE,
    top_p=TOP_P,
    max_tokens=MAX_TOKENS,
    google_api_key=GOOGLE_API_KEY
)


# ---------------------------------------------------------
# Load the embedding model
# ---------------------------------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name=EMBED_MODEL,
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)


# ---------------------------------------------------------
# Load the saved FAISS vector store
# ---------------------------------------------------------

vectorstore = FAISS.load_local(
    VECTORSTORE_PATH,
    embeddings,
    allow_dangerous_deserialization=True
)

print(f"Vectors stored: {vectorstore.index.ntotal}")


# ---------------------------------------------------------
# Helper function: Validate incoming requests
# ---------------------------------------------------------

def get_request_data():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None, (
            jsonify({"error": "Request body must contain valid JSON."}),
            400
        )

    query = data.get("query")

    if not isinstance(query, str) or not query.strip():
        return None, (
            jsonify({"error": "Please provide a valid query."}),
            400
        )

    try:
        k = int(data.get("k", 4))

        if k < 1:
            raise ValueError

    except (TypeError, ValueError):
        return None, (
            jsonify({"error": "k must be a positive integer."}),
            400
        )

    return {
        "query": query.strip(),
        "k": k
    }, None


# ---------------------------------------------------------
# Default route
# ---------------------------------------------------------

@rag_api.get("/")
def home():

    return jsonify({
        "message": "Welcome to the AuroraStay RAG API!",
        "status": "running",
        "model": GEMINI_MODEL
    })


# ---------------------------------------------------------
# Relevant chunks endpoint
# ---------------------------------------------------------

@rag_api.post("/v1/relevant_chunks")
def relevant_chunks():

    data, error = get_request_data()

    if error:
        return error

    query = data["query"]
    k = data["k"]

    chunks = retrieve(
        query=query,
        k=k,
        vectorstore=vectorstore
    )

    return jsonify({
        "query": query,
        "k": k,
        "relevant_chunks": chunks
    })


# ---------------------------------------------------------
# Answer with relevant chunks endpoint
# ---------------------------------------------------------

@rag_api.post("/v1/answer_with_relevant_chunks")
def answer_with_relevant_chunks():

    data, error = get_request_data()

    if error:
        return error

    query = data["query"]
    k = data["k"]

    generated_answer, chunks = rag(
        query=query,
        k=k,
        model=llm,
        vectorstore=vectorstore
    )

    return jsonify({
        "query": query,
        "k": k,
        "model": GEMINI_MODEL,
        "temperature": TEMPERATURE,
        "top_p": TOP_P,
        "max_tokens": MAX_TOKENS,
        "relevant_chunks": chunks,
        "answer": generated_answer
    })


# ---------------------------------------------------------
# Answer endpoint
# ---------------------------------------------------------

@rag_api.post("/v1/answer")
def answer():

    data, error = get_request_data()

    if error:
        return error

    query = data["query"]
    k = data["k"]

    generated_answer, _ = rag(
        query=query,
        k=k,
        model=llm,
        vectorstore=vectorstore
    )

    return jsonify({
        "query": query,
        "answer": generated_answer
    })


# ---------------------------------------------------------
# Run the Flask application
# ---------------------------------------------------------

if __name__ == "__main__":

    rag_api.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
