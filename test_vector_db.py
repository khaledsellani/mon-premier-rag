from vector_db import VectorDB

chunks = [
    "Le chat bleu de Bob s'appelle Henri.",
    "La voiture violette de Marie roule à l'énergie solaire.",
    "Le chien jaune de Paul aboie en morse.",
    "Le poisson rouge de Sophie récite des poèmes.",
    "L'ordinateur vert de Lucas ne fonctionne que le mardi.",
]

db = VectorDB(chunks=chunks)

question = "Quelle est la couleur du chat de Bob ?"
results = db.retrieve(question, n=3)

print("Question :", question)
print("Chunks trouvés :")
for doc, dist in zip(results["documents"][0], results["distances"][0]):
    print(f"  - {doc} (distance: {dist:.4f})")