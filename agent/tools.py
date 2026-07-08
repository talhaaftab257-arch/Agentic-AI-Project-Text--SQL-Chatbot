import sqlite3
from database.db_manager import get_connection, DB_NAME

def get_schema_info() -> str:
    """Returns database schema information including table names, columns, and foreign keys."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Query all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [row[0] for row in cursor.fetchall()]
    
    schema_details = []
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table});")
        columns = cursor.fetchall()
        col_desc = []
        for col in columns:
            col_name = col[1]
            col_type = col[2]
            is_pk = " PRIMARY KEY" if col[5] == 1 else ""
            col_desc.append(f"  {col_name} {col_type}{is_pk}")
            
        # Get Foreign Keys
        cursor.execute(f"PRAGMA foreign_key_list({table});")
        fkeys = cursor.fetchall()
        fk_desc = []
        for fk in fkeys:
            fk_desc.append(f"  FOREIGN KEY({fk[3]}) REFERENCES {fk[2]}({fk[4]})")
            
        table_schema = f"Table: {table}\nColumns:\n" + "\n".join(col_desc)
        if fk_desc:
            table_schema += "\nConstraints:\n" + "\n".join(fk_desc)
        schema_details.append(table_schema)
        
    conn.close()
    return "\n\n".join(schema_details)

def run_query(query: str) -> str:
    """Safely runs an analytical SQL query against the database and returns results."""
    # Safety Check: check for destructive operations
    check_query = query.lower()
    for keyword in ["drop", "delete", "insert", "update", "alter", "truncate", "create"]:
        if keyword in check_query:
            # We must verify if it's not a column name or string literal, but simple check is:
            # If it's a standalone keyword:
            words = check_query.split()
            if keyword in words:
                return f"Error: Command '{keyword.upper()}' is not allowed to run in read-only environment."
                
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        if not rows:
            return "Query returned 0 rows."
        
        # Format as string
        colnames = [desc[0] for desc in cursor.description]
        results = [dict(zip(colnames, row)) for row in rows]
        
        # Pretty print representation
        formatted = f"Columns: {', '.join(colnames)}\n"
        for r in results[:20]: # Limit to top 20 for prompt size management
            formatted += str(r) + "\n"
        if len(results) > 20:
            formatted += f"...and {len(results) - 20} more rows."
        return formatted
    except Exception as e:
        return f"Database Error: {str(e)}"
    finally:
        if 'conn' in locals():
            conn.close()
