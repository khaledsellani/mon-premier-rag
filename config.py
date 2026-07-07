# Nom du modèle d'embedding (multilingue, léger)
EMBEDDING_MODEL_NAME = "distiluse-base-multilingual-cased-v2"

# Nom du modèle de génération (LLM principal)
LLM_MODEL_NAME = "openai/gpt-oss-120b"

# Chemin où sera persistée la base vectorielle
CHROMA_DB_PATH = "./chroma_db"

# Nom de la collection ChromaDB
COLLECTION_NAME = "mon_premier_rag"