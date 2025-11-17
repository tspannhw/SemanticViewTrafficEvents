import snowflake.connector
import os
import sys

# Try SSO authentication
try:
    account = 'sfsenorthamerica-tspann_aws1'
    user = 'tspann'
    
    print(f"Connecting to Snowflake using SSO...")
    print(f"  Account: {account}")
    print(f"  User: {user}")
    print(f"  Database: DEMO")
    print(f"  Schema: DEMO")
    print(f"\nA browser window should open for authentication...")
    
    conn = snowflake.connector.connect(
        account=account,
        user=user,
        authenticator='externalbrowser',  # Use SSO
        warehouse='COMPUTE_WH',
        database='DEMO',
        schema='DEMO'
    )
    
    cursor = conn.cursor()
    
    # Show tables
    print("\n=== TABLES IN DEMO.DEMO ===")
    cursor.execute("SHOW TABLES IN DEMO.DEMO")
    tables = cursor.fetchall()
    
    table_names = []
    for table in tables:
        table_name = table[1]  # Table name is typically in the second column
        table_names.append(table_name)
        print(f"Table: {table_name}")
    
    print("\n=== VIEWS IN DEMO.DEMO ===")
    # Show views
    cursor.execute("SHOW VIEWS IN DEMO.DEMO")
    views = cursor.fetchall()
    
    view_names = []
    for view in views:
        view_name = view[1]  # View name is typically in the second column
        view_names.append(view_name)
        print(f"View: {view_name}")
    
    # Describe each table/view to understand structure
    all_objects = table_names + view_names
    
    for obj_name in all_objects:
        print(f"\n=== STRUCTURE OF {obj_name} ===")
        try:
            cursor.execute(f"DESCRIBE TABLE DEMO.DEMO.{obj_name}")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  Column: {col[0]} | Type: {col[1]}")
        except Exception as e:
            print(f"  Error describing {obj_name}: {e}")
        
        # Show sample data
        print(f"\n=== SAMPLE DATA FROM {obj_name} (first 3 rows) ===")
        try:
            cursor.execute(f"SELECT * FROM DEMO.DEMO.{obj_name} LIMIT 3")
            rows = cursor.fetchall()
            if rows:
                for row in rows:
                    print(f"  {row}")
            else:
                print("  (No data)")
        except Exception as e:
            print(f"  Error querying {obj_name}: {e}")
    
    cursor.close()
    conn.close()
    
    print("\n=== EXPLORATION COMPLETE ===")
    
except Exception as e:
    print(f"\nError: {e}")
    print("\nPlease ensure:")
    print("1. You have access to the DEMO database and schema")
    print("2. Your SSO credentials are configured correctly")
    print("3. You have the necessary permissions")
    sys.exit(1)

