# IT Support RAG Assistant

Assistant intelligent interne capable de répondre de manière fiable aux questions des techniciens IT à partir d’un PDF de support IT.

## Fonctionnalités
- **RAG Pipeline**: Utilisation de LangChain, ChromaDB et Gemini.
- **Backend FastAPI**: API sécurisée par JWT.
- **Database PostgreSQL**: Stockage des utilisateurs et de l'historique des requêtes.
- **MLOps**: Tracking des performances et des paramètres avec MLflow.
- **Analyse**: Clustering des questions utilisateurs via KMeans pour identifier les sujets récurrents.
- **Industrialisation**: Docker Compose et Kubernetes (Minikube).

## Installation

### 1. Prérequis
- Python 3.10+
- Docker & Docker Compose
- Minikube (pour le déploiement K8s)
- Une clé API Google Gemini (`GOOGLE_API_KEY`)

### 2. Configuration
Créez un fichier `.env` à la racine :
```env
GOOGLE_API_KEY=votre_cle_api
SECRET_KEY=votre_secret_jwt
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=assistant_rag
POSTGRES_HOST=localhost
MLFLOW_TRACKING_URI=http://localhost:5000
```

### 3. Installation locale
```bash
pip install -r requirements.txt
```

### 4. Initialisation des données
Générez le PDF exemple et ingérez-le :
```bash
python scripts/generate_dummy_pdf.py
python scripts/ingest.py
```

### 5. Lancement avec Docker Compose
```bash
docker-compose up --build
```

### 6. Déploiement Kubernetes
```bash
kubectl apply -f k8s/postgres.yaml
# Créez le secret pour la clé API
kubectl create secret generic rag-secrets --from-literal=google-api-key=VOTRE_CLE_API
kubectl apply -f k8s/deployment.yaml
```

## Utilisation de l'API
- **Documentation**: Accessibles sur `http://localhost:8000/docs` via Swagger UI.
- **Auth**: Utilisez `POST /auth/register` puis `POST /auth/login` pour obtenir un token.
- **Query**: `POST /query` avec une question IT.
- **Clustering**: Exécutez `python scripts/cluster_queries.py` pour regrouper les questions en base.
