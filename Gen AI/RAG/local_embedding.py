from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

class LocalEmbeddings:
    def __init__(self):
        self.ef = DefaultEmbeddingFunction()

    def embed_documents(self, texts):
        return [[float(x) for x in v] for v in self.ef(texts)]

    def embed_query(self, text):
        return self.embed_documents([text])[0]