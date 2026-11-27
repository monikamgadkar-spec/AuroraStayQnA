
from langchain_google_genai import ChatGoogleGenerativeAI


# Retrieve the top-k relevant chunks from the FAISS vector store
def retrieve(query: str, k: int = 4, vectorstore=None) -> list[str]:

    if vectorstore is None:
        raise ValueError("Please provide a FAISS vectorstore.")

    results = vectorstore.similarity_search(query, k=k)

    return [
        f"Content:\n{r.page_content}\n\nMetadata:\n{r.metadata}"
        for r in results
    ]


# Generate an answer using Gemini and the retrieved hotel information
def generate(query: str, retrieved_chunks: list[str], model) -> str:

    prompt = f"""
    You are AuroraStay's AI guest support assistant.

    Your task is to answer guest questions using the retrieved
    AuroraStay hotel policy and property information.

    Guest Question:
    {query}

    Retrieved Information:
    {retrieved_chunks}

    Instructions:

    1. Use only information explicitly supported by the retrieved
       AuroraStay documents.

    2. Do not use outside knowledge, assumptions, or invented
       hotel policies.

    3. Answer the guest's specific question directly.

    4. Include all relevant conditions, fees, limits, exceptions,
       restrictions, and applicable property-specific details.

    5. Do not confuse information between different properties.

    6. For cancellation, refunds, and booking changes, follow the
       specific rate plan and booking channel terms.

    7. For property-specific charges such as parking, breakfast,
       and pet fees, mention the correct property and applicable
       amount when supported by the retrieved information.

    8. For accessibility-related questions, do not assume that
       every accessible room has the same features. Explain that
       the specific requested feature should be confirmed.

    9. Do not promise refunds, fee waivers, complimentary services,
       or exceptions unless explicitly supported by the documents.

    10. If the retrieved information is insufficient, respond:
        "The available AuroraStay documents do not contain enough
        information to answer this question. Please contact the
        property team for confirmation."

    11. If retrieved documents contain conflicting information,
        clearly explain the conflict instead of choosing an
        unsupported answer.

    12. Keep the response concise, professional, polite, and
        easy for a hotel guest to understand.

    Answer:
    """

    response = model.invoke(prompt)

    return response.content


# Complete RAG pipeline
def rag(
    query: str,
    k: int = 4,
    model=None,
    vectorstore=None
):

    if model is None:
        raise ValueError("Please provide a Gemini LLM model.")

    if vectorstore is None:
        raise ValueError("Please provide a FAISS vectorstore.")

    # Retrieve relevant hotel policy chunks
    retrieved_chunks = retrieve(
        query=query,
        k=k,
        vectorstore=vectorstore
    )

    # Generate the answer using the supplied Gemini model
    answer = generate(
        query=query,
        retrieved_chunks=retrieved_chunks,
        model=model
    )

    return answer, retrieved_chunks
