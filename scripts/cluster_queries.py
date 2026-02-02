from app.database import SessionLocal
from app.clustering import ClusteringService

def run_clustering():
    db = SessionLocal()
    try:
        service = ClusteringService(n_clusters=3) # Example
        service.group_queries(db)
    finally:
        db.close()

if __name__ == "__main__":
    run_clustering()
