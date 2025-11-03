
def get_table_summary_prompt(schema, table_name, column_desc,relationships):
    """
    Generate a prompt to summarize the table structure.
    """
    return [
        {
            "role": "system",
            "content": (
                "You are a data analysis expert who describes database tables clearly. "
                "Given a database schema, table name, and column descriptions, "
            
            )
        },
        {
            "role": "user",
                        "content": f"""
            Schema: {schema}
            Table: {table_name}

            Columns:
            {column_desc}

            Relationships with other tables:
            {relationships}

            Task:
            Generate a concise summary in paragraph of this table 
            mention table name and  schema name.
            describe in short overview of the table in 10 words.

            Mention all columns name and their datatypes Example: column_name (data_type), ...
            Mention the relationships if any with other tables in the database.
            Also mention type of information you can get using this table.

            Only give one whole paragraph  
            """
                    }
                ]
