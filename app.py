import streamlit as st
import tempfile
from pathlib import Path

from src.document_loader import load_document
from src.chunker import create_chunks
from src.embeddings import MultilingualEmbedder
from src.vector_store import VectorStore
from src.context_manager import build_context
from src.rag_pipeline import ask_qwen


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Multilingual Document Q&A",
    page_icon="📚",
    layout="centered"
)


# ============================================================
# TITLE
# ============================================================

st.title("📚 Multilingual Document Q&A")

st.write(
    "Upload a document, select your answer language, "
    "and ask a question."
)


# ============================================================
# SESSION STATE
# ============================================================

if "document_ready" not in st.session_state:
    st.session_state.document_ready = False

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "embedder" not in st.session_state:
    st.session_state.embedder = None

if "document_name" not in st.session_state:
    st.session_state.document_name = None

if "chunks" not in st.session_state:
    st.session_state.chunks = []


# ============================================================
# LANGUAGE SELECTION
# ============================================================

language = st.selectbox(
    "🌐 Answer language",
    [
        "English",
        "Hindi",
        "Marathi",
        "Gujarati",
        "Tamil",
        "Telugu",
        "Kannada",
        "Bengali",
        "Punjabi",
        "Malayalam"
    ]
)


# ============================================================
# DOCUMENT UPLOAD
# ============================================================

uploaded_file = st.file_uploader(
    "📁 Upload a document",
    type=["docx", "txt", "pdf"]
)


# ============================================================
# PROCESS DOCUMENT
# ============================================================

if uploaded_file is not None:

    st.success(
        f"Uploaded: {uploaded_file.name}"
    )

    if st.button("🔄 Process Document"):

        with st.spinner("Processing document..."):

            try:

                # ------------------------------------------------
                # Save uploaded file temporarily
                # ------------------------------------------------

                suffix = Path(uploaded_file.name).suffix

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=suffix
                ) as tmp:

                    tmp.write(
                        uploaded_file.getbuffer()
                    )

                    temp_path = tmp.name


                # ------------------------------------------------
                # Load document
                # ------------------------------------------------

                st.write("📄 Loading document...")

                sections = load_document(temp_path)

                if not sections:

                    st.error(
                        "No text could be extracted from the document."
                    )

                    st.stop()


                st.write(
                    f"✅ Loaded {len(sections)} document sections."
                )


                # ------------------------------------------------
                # Create chunks
                # IMPORTANT:
                # create_chunks requires source_name
                # ------------------------------------------------

                st.write("✂️ Creating chunks...")

                chunks = create_chunks(
                    sections,
                    uploaded_file.name
                )

                if not chunks:

                    st.error(
                        "No chunks were created from the document."
                    )

                    st.stop()


                st.write(
                    f"✅ Created {len(chunks)} chunks."
                )


                # ------------------------------------------------
                # Load embedding model
                # ------------------------------------------------

                if st.session_state.embedder is None:

                    with st.spinner(
                        "Loading multilingual embedding model..."
                    ):

                        st.session_state.embedder = (
                            MultilingualEmbedder()
                        )


                embedder = st.session_state.embedder


                # ------------------------------------------------
                # Build FAISS vector store
                # ------------------------------------------------

                st.write(
                    "🔎 Building vector index..."
                )

                store = VectorStore(
                    index_path="data/index/uploaded_index.faiss",
                    metadata_path="data/index/uploaded_metadata.json"
                )

                store.build(
                    chunks,
                    embedder
                )

                store.save()


                # ------------------------------------------------
                # Save in session
                # ------------------------------------------------

                st.session_state.vector_store = store
                st.session_state.document_ready = True
                st.session_state.document_name = uploaded_file.name
                st.session_state.chunks = chunks


                st.success(
                    f"✅ Document processed successfully! "
                    f"{len(chunks)} chunks created."
                )


            except Exception as e:

                st.error(
                    f"❌ Document processing failed: {e}"
                )

                st.exception(e)


# ============================================================
# QUESTION AREA
# ============================================================

if st.session_state.document_ready:

    st.divider()

    st.header("💬 Ask a question")

    st.info(
        f"Document: {st.session_state.document_name}"
    )

    question = st.text_area(
        "Your question",
        placeholder=(
            "Example: What does this document say about "
            "the early life of Shivaji Maharaj?"
        ),
        height=120
    )


    # ========================================================
    # ANSWER
    # ========================================================

    if st.button("🔍 Get Answer"):

        if not question.strip():

            st.warning(
                "Please enter a question."
            )

            st.stop()


        try:

            # ------------------------------------------------
            # Get objects
            # ------------------------------------------------

            store = st.session_state.vector_store
            embedder = st.session_state.embedder


            if store is None:

                st.error(
                    "Vector store is not available. "
                    "Please process the document again."
                )

                st.stop()


            if embedder is None:

                st.error(
                    "Embedding model is not available."
                )

                st.stop()


            # ------------------------------------------------
            # Semantic search
            # ------------------------------------------------

            with st.spinner(
                "Searching the document..."
            ):

                results = store.search(
                    question,
                    embedder,
                    top_k=5
                )


            if not results:

                st.warning(
                    "No relevant document sections were found."
                )

                st.stop()


            # ------------------------------------------------
            # Build context
            # ------------------------------------------------

            context = build_context(
                results,
                min_score=0.30,
                max_chunks=4,
                max_chars=5000
            )


            if not context.strip():

                st.warning(
                    "No sufficiently relevant context was found "
                    "in the document."
                )

                st.stop()


            # ------------------------------------------------
            # Build grounded prompt
            # ------------------------------------------------

            prompt = f"""
You are a document question-answering assistant.

Answer the user's question using ONLY the document
context provided below.

Do NOT use outside knowledge.

Do NOT say that you cannot access the uploaded document.

Do NOT invent facts.

If the answer is not contained in the document context,
say clearly:

"The document does not contain enough information to answer this question."

Answer in: {language}

Keep the answer clear and concise.

DOCUMENT CONTEXT:
-----------------
{context}
-----------------

USER QUESTION:
{question}

ANSWER:
"""


            # ------------------------------------------------
            # Send to Qwen
            # ------------------------------------------------

            with st.spinner(
                "Generating answer with Qwen..."
            ):

                answer = ask_qwen(prompt)


            # ------------------------------------------------
            # Display answer
            # ------------------------------------------------

            st.header("✅ Answer")

            st.write(answer)


            # ------------------------------------------------
            # Retrieved sources
            # ------------------------------------------------

            with st.expander(
                "📚 Retrieved document sources"
            ):

                for i, result in enumerate(
                    results,
                    start=1
                ):

                    score = result.get(
                        "score",
                        0
                    )

                    source = result.get(
                        "source",
                        ""
                    )

                    page = result.get(
                        "page"
                    )

                    text = result.get(
                        "text",
                        ""
                    )

                    st.markdown(
                        f"### Context {i}"
                    )

                    st.write(
                        f"**Score:** {score:.4f}"
                    )

                    st.write(
                        f"**Source:** {source}"
                    )

                    if page is not None:

                        st.write(
                            f"**Page:** {page}"
                        )

                    st.write(text)

                    st.divider()


        except Exception as e:

            st.error(
                f"❌ Question answering failed: {e}"
            )

            st.exception(e)


# ============================================================
# INITIAL MESSAGE
# ============================================================

else:

    st.info(
        "Upload and process a document first."
    )