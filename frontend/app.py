

import os
import streamlit as st
import requests

# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:7860")

# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Aurora Stays",
    page_icon="🏨",
    layout="wide"
)

# ---------------------------------------------------------
# Sidebar - Retrieval parameters
# ---------------------------------------------------------

with st.sidebar:
    st.header("⚙️ Parameters")

    k = st.slider(
        "Number of chunks to retrieve",
        min_value=1,
        max_value=10,
        value=4,
        help="Number of relevant chunks fetched from the vector store."
    )

# ---------------------------------------------------------
# Main area
# ---------------------------------------------------------

st.title("🏨 Aurora Stays")
st.write("Ask a question about Aurora Stays hotel policies.")

response_type = st.radio(
    "Response mode",
    ["Answer only", "Answer + Relevant Chunks"],
    horizontal=True
)

query = st.text_input(
    "Your question",
    placeholder="e.g., What is the cancellation policy?"
)

# ---------------------------------------------------------
# Submit
# ---------------------------------------------------------

if st.button("Submit", type="primary"):

    if not query.strip():
        st.warning("Please enter a question.")

    else:
        if response_type == "Answer only":
            endpoint = "/v1/answer"
        else:
            endpoint = "/v1/answer_with_relevant_chunks"

        payload = {
            "query": query.strip(),
            "k": k
        }

        try:
            with st.spinner("Getting your answer..."):
                response = requests.post(
                    f"{BACKEND_URL}{endpoint}",
                    json=payload,
                    timeout=120
                )

            if response.ok:
                result = response.json()

                st.subheader("Answer")

                answer_data = result.get("answer", "No answer returned.")

                # Extract the actual answer from Gemini's response
                if isinstance(answer_data, list) and answer_data:
                    answer_text = answer_data[0].get("text", "No answer returned.")
                elif isinstance(answer_data, dict):
                    answer_text = answer_data.get("text", "No answer returned.")
                else:
                    answer_text = answer_data

                st.markdown(answer_text)

                if response_type == "Answer + Relevant Chunks":
                    st.subheader("Relevant Chunks")

                    chunks = result.get("relevant_chunks", [])

                    if chunks:
                        for i, chunk in enumerate(chunks, start=1):
                            with st.expander(f"Chunk {i}"):
                                st.write(chunk)
                    else:
                        st.info("No relevant chunks were returned.")

            else:
                st.error(
                    f"Backend error ({response.status_code}): "
                    f"{response.text[:500]}"
                )

        except requests.exceptions.Timeout:
            st.error("The backend took too long to respond. Please try again.")

        except requests.exceptions.ConnectionError:
            st.error(
                "Unable to connect to the backend. "
                "Please check that the Flask API is running."
            )

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")

        except ValueError:
            st.error("The backend returned an invalid JSON response.")
