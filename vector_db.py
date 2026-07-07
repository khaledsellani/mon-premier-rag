import chromadb
from sentence_transformers import SentenceTransformer
import os

from config import EMBEDDING_MODEL_NAME, CHROMA_DB_PATH, COLLECTION_NAME


class VectorDB:
    def __init__(self, chunks=None):
        db_exists = os.path.exists(CHROMA_DB_PATH)

        if db_exists:
            # Cas 1 : la base existe déjà -> on recharge
            self._reload()
        elif chunks is not None:
            # Cas 2 : pas de base, mais on a des chunks -> on crée
            self._create(chunks)
        else:
            # Cas 3 : pas de base, pas de chunks -> erreur explicite
            raise ValueError(
                "Aucune base vectorielle trouvée à cet emplacement, "
                "et aucun chunk fourni pour en créer une."
            )
            
    def _create(self, chunks):
        # 1. Charger le modèle d'embedding
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)

        # 2. Ouvrir un client ChromaDB persistant
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

        # 3. Créer la collection, en stockant le nom du modèle dans les metadata
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"embedding_model": EMBEDDING_MODEL_NAME}
        )

        # 4. Encoder tous les chunks
        embeddings = self.model.encode(
            chunks,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        # 5. Les insérer avec un id unique, le texte, le vecteur, et une métadonnée de source
        self.collection.add(
            ids=[f"chunk_{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=embeddings.tolist(),
            metadatas=[{"source": f"chunk_{i}"} for i in range(len(chunks))]
        )

    def _reload(self):
        # 1. Ouvrir le client persistant sur le même chemin
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

        # 2. Récupérer la collection existante
        self.collection = self.client.get_collection(name=COLLECTION_NAME)

        # 3. Lire le nom du modèle dans les métadonnées de la collection
        embedding_model_name = self.collection.metadata["embedding_model"]

        # 4. Charger CE modèle-là (pas forcément celui de config.py !)
        self.model = SentenceTransformer(embedding_model_name)

    def retrieve(self, question, n=3):
        # Encoder la question avec le même modèle que celui utilisé pour indexer
        question_embedding = self.model.encode(
            [question],
            normalize_embeddings=True
        )

        # Interroger la collection pour les n plus proches
        results = self.collection.query(
            query_embeddings=question_embedding.tolist(),
            n_results=n
        )

        return results