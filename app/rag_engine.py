import os
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

class RAGEngine:
    def __init__(self, pdf_path=None, persist_directory="data/chroma_db"):
        self.persist_directory = persist_directory
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = None
        self.qa_chain = None
        
        if pdf_path:
            self.ingest(pdf_path)
        else:
            self.load_vector_store()

    def ingest(self, pdf_path):
        """Loads PDF, chunks it, and stores it in ChromaDB."""
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100,
            add_start_index=True
        )
        chunks = text_splitter.split_documents(documents)
        
        self.vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )
        self.vector_store.persist()
        print(f"Ingested {len(chunks)} chunks into ChromaDB.")

    def load_vector_store(self):
        """Loads the existing ChromaDB vector store."""
        if os.path.exists(self.persist_directory):
            self.vector_store = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
        else:
            print("Vector store not found. Please ingest a PDF first.")

    def get_qa_chain(self):
        """Initializes and returns the RetrievalQA chain."""
        if not self.vector_store:
            self.load_vector_store()
            if not self.vector_store:
                return None
        
        # Use Gemini 1.5 Flash or Pro
        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
        )

        template = """Vous êtes un assistant intelligent interne pour les techniciens IT. 
Utilisez les éléments de contexte suivants pour répondre à la question. 
Si vous ne connaissez pas la réponse à partir du contexte, dites simplement que vous ne savez pas, ne tentez pas d'inventer une réponse.
Répondez de manière professionnelle et concise.

Contexte: {context}

Question: {question}

Réponse:"""
        
        QA_CHAIN_PROMPT = PromptTemplate.from_template(template)

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 3}),
            return_source_documents=True,
            chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
        )
        return self.qa_chain

    def query(self, question: str):
        """Executes a query and returns the answer and source documents."""
        if not self.qa_chain:
            self.get_qa_chain()
            if not self.qa_chain:
                return {"answer": "Engine not initialized. No database found.", "sources": []}
        
        result = self.qa_chain({"query": question})
        return {
            "answer": result["result"],
            "sources": [doc.metadata for doc in result["source_documents"]]
        }

if __name__ == "__main__":
    # Test script
    engine = RAGEngine(pdf_path="data/it_support_v1.pdf")
    response = engine.query("Comment réinitialiser un mot de passe ?")
    print(f"Question: Comment réinitialiser un mot de passe ?")
    print(f"Réponse: {response['answer']}")
