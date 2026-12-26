from embeddings import generate_embedding

result = generate_embedding("What is Java?")

print(result)
print("Vector dimensions:", len(result))
