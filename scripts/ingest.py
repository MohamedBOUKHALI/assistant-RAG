from app.rag_engine import RAGEngine
import os

def run_ingestion():
    pdf_file = "data/it_support_v1.pdf"
    if not os.path.exists(pdf_file):
        print(f"Error: {pdf_file} not found. Run scripts/generate_dummy_pdf.py first.")
        return
        
    print(f"Starting ingestion of {pdf_file}...")
    engine = RAGEngine(pdf_path=pdf_file)
    print("Ingestion completed successfully.")

if __name__ == "__main__":
    run_ingestion()
