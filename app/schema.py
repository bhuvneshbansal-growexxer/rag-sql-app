import pyodbc
from app.utils import save_json

class SQLServerDB:
    def __init__(self, server="localhost", port=1433, database="AdventureWorks2022", user="sa", password="Zxcvbnm@123"):
        """
        Initialize the SQLServerDB object with connection parameters.
        """
        self.server = server
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.conn = None

    def connect(self):
        """
        Establish a connection to the SQL Server database.
        """
        try:
            conn_str = (
                f"DRIVER={{ODBC Driver 18 for SQL Server}};"
                f"SERVER={self.server},{self.port};"
                f"DATABASE={self.database};"
                f"UID={self.user};"
                f"PWD={self.password};"
                f"TrustServerCertificate=Yes;"
            )
            self.conn = pyodbc.connect(conn_str)
            print("Connection successful!")
        except pyodbc.Error as e:
            print("Error connecting to SQL Server:", e)
            self.conn = None

    def close(self):
        """
        Close the database connection.
        """
        if self.conn:
            self.conn.close()
            print("Connection closed.")

    def get_tables(self):
        query = """
        SELECT TABLE_SCHEMA, TABLE_NAME 
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_TYPE = 'BASE TABLE';
        """
        cursor = self.conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()

    def get_columns(self, schema_name, table_name):
        query = f"""
        SELECT 
            c.COLUMN_NAME,
            c.DATA_TYPE,
            CASE 
                WHEN EXISTS (
                    SELECT 1
                    FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
                    JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
                        ON kcu.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
                    WHERE tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
                    AND kcu.TABLE_NAME = c.TABLE_NAME
                    AND kcu.COLUMN_NAME = c.COLUMN_NAME
                    AND kcu.TABLE_SCHEMA = c.TABLE_SCHEMA
                ) THEN 1 ELSE 0
            END AS IsPrimaryKey,
            CASE 
                WHEN EXISTS (
                    SELECT 1
                    FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
                    JOIN INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
                        ON kcu.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
                    WHERE tc.CONSTRAINT_TYPE = 'FOREIGN KEY'
                    AND kcu.TABLE_NAME = c.TABLE_NAME
                    AND kcu.COLUMN_NAME = c.COLUMN_NAME
                    AND kcu.TABLE_SCHEMA = c.TABLE_SCHEMA
                ) THEN 1 ELSE 0
            END AS IsForeignKey
        FROM INFORMATION_SCHEMA.COLUMNS c
        WHERE c.TABLE_NAME = '{table_name}' 
        AND c.TABLE_SCHEMA = '{schema_name}';
        """
        cursor = self.conn.cursor()
        cursor.execute(query)
        columns = []
        for row in cursor.fetchall():
            columns.append({
                "name": row.COLUMN_NAME,
                "data_type": row.DATA_TYPE,
                "is_primary_key": bool(row.IsPrimaryKey),
                "is_foreign_key": bool(row.IsForeignKey)
            })
        return columns

    def get_relationships(self, schema_name, table_name):
        full_table_name = f"[{schema_name}].[{table_name}]"
        query = f"""
        SELECT 
            c1.name AS column_name,
            OBJECT_SCHEMA_NAME(fk.referenced_object_id) AS referenced_schema,
            OBJECT_NAME(fk.referenced_object_id) AS referenced_table,
            c2.name AS referenced_column
        FROM sys.foreign_keys fk
        INNER JOIN sys.foreign_key_columns fkc ON fkc.constraint_object_id = fk.object_id
        INNER JOIN sys.columns c1 ON fkc.parent_object_id = c1.object_id AND fkc.parent_column_id = c1.column_id
        INNER JOIN sys.columns c2 ON fkc.referenced_object_id = c2.object_id AND fkc.referenced_column_id = c2.column_id
        WHERE fk.parent_object_id = OBJECT_ID('{full_table_name}');
        """
        cursor = self.conn.cursor()
        cursor.execute(query)
        relationships = []
        for row in cursor.fetchall():
            relationships.append({
                "column": row.column_name,
                "references_schema": row.referenced_schema,
                "references_table": row.referenced_table,
                "references_column": row.referenced_column
            })
        return relationships

    def generate_json(self):
        if not self.conn:
            print("Not connected to database")
            return {}

        schema_json = {"tables": []}
        tables = self.get_tables()
        for schema, table in tables:
            if schema == 'dbo':
                continue
            columns = self.get_columns(schema, table)
            relationships = self.get_relationships(schema, table)

            # Update foreign key flag based on relationships
            for rel in relationships:
                for col in columns:
                    if col["name"] == rel["column"]:
                        col["is_foreign_key"] = True

            table_dict = {
                "schema": schema,
                "table_name": table,
                "columns": columns,
                "relationships": relationships
            }
            schema_json["tables"].append(table_dict)

        return schema_json



if __name__ == "__main__":
    db = SQLServerDB()
    db.connect()
    results = db.generate_json()
    if results:
        save_json("json/schema.json", results)
    db.close()