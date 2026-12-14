from sentence_transformers import SentenceTransformer

# Load pretrained embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# Generate an embedding from text
def generate_embedding(text: str):
    return model.encode(text, normalize_embeddings=True).tolist()


# Test embedding generation
if __name__ == "__main__":
    embedding = generate_embedding("MRI biomarkers for Alzheimer's disease")

    print("Dimensions:", len(embedding))
    print("First 10 values:", embedding[:10])