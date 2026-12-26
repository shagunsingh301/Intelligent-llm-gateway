from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

sentence1 = "What is Java?"
sentence2 = "How to cook pasta?"

# Convert sentences into vectors
embedding1 = model.encode(sentence1)
embedding2 = model.encode(sentence2)

# Compare their similarity
similarity = cos_sim(embedding1, embedding2)

print("Similarity:", similarity.item())