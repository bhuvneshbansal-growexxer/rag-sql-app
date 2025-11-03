from app.llm import llm_client
from app.prompt import get_table_summary_prompt
from app.utils import save_json



def summarize_table(table_info):
        """
        Generate summary for one table entry.
        """
        schema = table_info.get("schema", "Unknown")
        table_name = table_info.get("table_name", "Unknown")
        columns = table_info.get("columns", [])
        relationships = table_info.get("relationships", [])


        # Build readable column description
        column_desc = "\n".join(
            [f"- {col['name']} ({col['data_type']})" for col in columns]
        )
        if relationships:
            rel_desc = "\n".join(
                [
                    f"- {rel['column']} → {rel['references_schema']}.{rel['references_table']}({rel['references_column']})"
                    for rel in relationships
                ]
            )
        else:
            rel_desc = "No relationships found."

        summary = llm_client.generate(get_table_summary_prompt(schema, table_name, column_desc,rel_desc))
        return summary


def summarize_all_tables(json_data):
    """
    Loop over all tables in the JSON and summarize each.
    Returns a list of dicts combining table metadata (no columns) + only table_description.
    """
    summaries = []

    for table in json_data.get("tables", []):

        key = f"{table.get('schema')}.{table.get('table_name')}"
        print(f"\nSummarizing: {key}")

        # Get the summary (may include multiple fields)
        table_summary = summarize_table(table)
        print(f" Summary==============================================: {table_summary}")

        # Remove 'columns' from metadata
        metadata = {k: v for k, v in table.items() if k != "columns"}

        # Merge metadata + only table_description
        merged = {**metadata, "table_description": table_summary}

        summaries.append(merged)

    return summaries


if __name__ == "__main__":
    import json

    # Load sample schema JSON
    with open("json/schema.json", "r") as f:
        schema_json = json.load(f)

    # Summarize all tables
    summarized_tables = summarize_all_tables(schema_json)

    save_json(summarized_tables, "json/summarized_tables.json")

    
