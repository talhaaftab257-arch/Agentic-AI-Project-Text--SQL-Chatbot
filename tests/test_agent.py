import unittest
import os
from database.db_manager import get_connection, execute_query
from agent.tools import get_schema_info, run_query

class TestDatabaseAndTools(unittest.TestCase):
    
    def test_schema_fetching(self):
        schema = get_schema_info()
        self.assertIn("Table: customers", schema)
        self.assertIn("Table: leads", schema)
        self.assertIn("Table: appointments", schema)
        self.assertIn("Table: invoices", schema)
        self.assertIn("Table: payments", schema)
        
    def test_safe_queries(self):
        # Querying should be allowed
        res = run_query("SELECT count(*) as cnt FROM customers;")
        self.assertNotIn("Error:", res)
        self.assertIn("cnt", res)
        
        # Destructive ops should block
        res_destructive = run_query("DROP TABLE customers;")
        self.assertTrue(res_destructive.startswith("Error: Command 'DROP' is not allowed"))

if __name__ == "__main__":
    unittest.main()
