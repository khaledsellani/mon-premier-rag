import os
from groq import Groq
from dotenv import load_dotenv

from config import LLM_MODEL_NAME
from moderator import Moderator
from vector_db import VectorDB

load_dotenv()


class RAG:
    def __init__(self, chunks=None):
        # 1. Client Groq pour le LLM principal
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))

        # 2. Le modérateur
        self.moderator = Moderator()

        # 3. La base vectorielle (recharge si elle existe, sinon crée avec les chunks fournis)
        self.vector_db = VectorDB(chunks=chunks)

        # 4. Charger le prompt système à trous
        with open("prompts/rag_prompt.txt", "r", encoding="utf-8") as f:
            self.system_prompt_template = f.read()

    def answer_question(self, question):
        # 1. Modération AVANT tout le reste
        moderation_result = self.moderator.moderate(question)

        if moderation_result["is_prompt_injection"]:
            return "Désolé, je ne peux pas traiter cette demande."

        # 2. Récupérer les chunks les plus pertinents
        retrieval_results = self.vector_db.retrieve(question, n=3)
        chunks = retrieval_results["documents"][0]

        # 3. Construire le prompt système en remplaçant le marqueur
        chunks_text = "\n".join(f"- {chunk}" for chunk in chunks)
        system_prompt = self.system_prompt_template.replace("{{Chunks}}", chunks_text)

        # 4. Appeler le LLM principal
        response = self.client.chat.completions.create(
            model=LLM_MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ]
        )

        return response.choices[0].message.content