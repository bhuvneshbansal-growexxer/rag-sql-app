from pymilvus import (
    connections, FieldSchema, CollectionSchema, DataType, Collection
)
from dotenv import load_dotenv

import numpy as np
import os

load_dotenv()


class MilvusManager:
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

        # 1️⃣ Create collection
        fields = self.field_schema()
        schema = CollectionSchema(fields, description=description)
        collection = Collection(name=name, schema=schema)
        print(f"Collection '{name}' created with dimension {dim}")

        # 2️⃣ Create index
        index_params = {
            "metric_type": metric_type,
            "index_type": "HNSW",
            "params": {"M": 8, "efConstruction": 64}
        }
        collection.create_index(field_name="embedding", index_params=index_params)
        print(f"✅ Index created on collection '{name}' with type {index_params['index_type']}")

        return collection, index_params



    def insert_vectors(self, collection_name: str, vectors):
        """Insert list of vectors into the collection."""
        collection = Collection(collection_name)
        mr = collection.insert([vectors])
        print(f" Inserted {len(vectors)} vectors into '{collection_name}'")
        return mr
    

if __name__ == "__main__":
    milvus_manager = MilvusManager()

