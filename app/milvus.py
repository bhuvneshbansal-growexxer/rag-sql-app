from pymilvus import (
    connections, FieldSchema, CollectionSchema, DataType, Collection
)
from dotenv import load_dotenv

import numpy as np
import os

load_dotenv()


class MilvusCollectionManager:
    def __init__(self, uri: str = os.getenv("MILVUS_URI"), token: str = os.getenv("MILVUS_TOKEN"), alias: str = "default"):
        """Initialize and connect to Milvus/Zilliz cluster."""
        self.uri = uri
        self.token = token
        self.alias = alias
        self.connection = self.create_connection()
    
    def create_connection(self):
        """Create a connection to the Milvus cluster."""
        connection = connections.connect(alias=self.alias, uri=self.uri, token=self.token)
        print(f"Connected to Milvus at {connection} {self.uri} with alias '{self.alias}'")
        return connection
    
    def field_schema(self):
        """Define the field schema for the collection."""
        id_field = FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True)
        vector_field = FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=128)
        table_name_field = FieldSchema(name="table_name",  dtype=DataType.VARCHAR,max_length=25)
        database_name_field = FieldSchema(name="database_name",dtype=DataType.VARCHAR,max_length=25)
        description_field = FieldSchema( name="description",dtype=DataType.VARCHAR,  max_length=102)
        return [id_field, vector_field, table_name_field, database_name_field, description_field]


    def create_collection_with_index(self, name: str, dim: int = 128, description: str = "", metric_type="COSINE"):
        """Create a collection and automatically create an index on its vector field."""

        # Create collection
        fields = self.field_schema()
        schema = CollectionSchema(fields, description=description)
        collection = Collection(name=name, schema=schema)
        print(f"Collection '{name}' created with dimension {dim}")

        # Create index
        index_params = {
            "metric_type": metric_type,
            "index_type": "HNSW",
            "params": {"M": 8, "efConstruction": 64}
        }
        collection.create_index(field_name="embedding", index_params=index_params)
        print(f" Index created on collection '{name}' with type {index_params['index_type']}")

        return collection, index_params



    def insert_vectors(self, collection_name: str, vectors):
        """Insert list of vectors into the collection."""
        pass
    
class RetrievalMilvusCollectionManager:
    def __init__(self, uri: str = os.getenv("MILVUS_URI"), token: str = os.getenv("MILVUS_TOKEN"), alias: str = "default"):
        self.uri = uri
        self.token = token
        self.alias = alias
    
    def load_collection(self, collection_name: str):
        """Load an existing collection from Milvus."""
        collection = Collection(name=collection_name)
        collection.load()
        print(f"Collection '{collection_name}' loaded.")
        return collection

    def search_vectors(self, collection: Collection, query_vectors, top_k: int = 5):
        """Search for similar vectors in the collection."""
        search_params = {
            "metric_type": "COSINE",
            "params": {"ef": 64}
        }
        results = collection.search(
            data=query_vectors,
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=None
        )
        return results
    

if __name__ == "__main__":
    milvus_manager = MilvusCollectionManager()
    # collection, index_params = milvus_manager.create_collection_with_index("example_collection", dim=128)

    retrieval_manager = RetrievalMilvusCollectionManager()
    loaded_collection = retrieval_manager.load_collection("example_collection")    
    

