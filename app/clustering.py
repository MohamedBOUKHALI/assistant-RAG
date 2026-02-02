from sklearn.cluster import KMeans
from langchain_community.embeddings import HuggingFaceEmbeddings
import numpy as np
from sqlalchemy.orm import Session
from . import models

class ClusteringService:
    def __init__(self, n_clusters=5):
        self.embeddings_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.n_clusters = n_clusters
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42)

    def group_queries(self, db: Session):
        """Fetches all queries from DB, clusters them, and updates their labels."""
        queries = db.query(models.Query).all()
        if len(queries) < self.n_clusters:
            print("Not enough queries to cluster.")
            return

        questions = [q.question for q in queries]
        embeddings = self.embeddings_model.embed_documents(questions)
        
        X = np.array(embeddings)
        labels = self.kmeans.fit_predict(X)

        for i, query in enumerate(queries):
            query.cluster = int(labels[i])
        
        db.commit()
        print(f"Clustered {len(queries)} questions into {self.n_clusters} groups.")

if __name__ == "__main__":
    # Test clustering with a dummy DB session if needed
    pass
