import snowflake.connector
import os
import sys

# Try different authentication methods
print("=" * 60)
print("SNOWFLAKE ENVIRONMENT EXPLORATION")
print("=" * 60)

# Configuration
account = 'sfsenorthamerica-tspann_aws1'
user = 'tspann'
database = 'DEMO'
schema = 'DEMO'

print(f"\nAttempting to connect to:")
print(f"  Account: {account}")
print(f"  User: {user}")
print(f"  Database: {database}")
print(f"  Schema: {schema}")

# Try SSO first
try:
    print("\n[1] Trying SSO/External Browser authentication...")
    conn = snowflake.connector.connect(
        account=account,
        user=user,
        authenticator='externalbrowser',
        warehouse='COMPUTE_WH',
        database=database,
        schema=schema
    )
    print("✓ Successfully connected with SSO!")
    
except Exception as e:
    print(f"✗ SSO failed: {e}")
    
    # Try environment variables
    print("\n[2] Trying environment variables...")
    password = os.environ.get('SNOWFLAKE_PASSWORD')
    if password:
        try:
            conn = snowflake.connector.connect(
                account=account,
                user=user,
                password=password,
                warehouse='COMPUTE_WH',
                database=database,
                schema=schema
            )
            print("✓ Successfully connected with password!")
        except Exception as e2:
            print(f"✗ Password authentication failed: {e2}")
            print("\nUnable to connect to Snowflake.")
            print("\nTo proceed, either:")
            print("1. Fix SSO configuration")
            print("2. Set SNOWFLAKE_PASSWORD environment variable")
            print("3. Provide connection details manually")
            sys.exit(1)
    else:
        print("✗ No password found in environment")
        print("\nUnable to connect to Snowflake.")
        print("\nPlease provide connection details or fix SSO setup.")
        sys.exit(1)

# If we got here, we're connected
try:
    cursor = conn.cursor()
    
    print("\n" + "=" * 60)
    print("EXPLORING TABLES AND VIEWS")
    print("=" * 60)
    
    # Show tables
    print(f"\n### TABLES IN {database}.{schema} ###")
    cursor.execute(f"SHOW TABLES IN {database}.{schema}")
    tables = cursor.fetchall()
    
    table_list = []
    for table in tables:
        table_name = table[1]
        table_list.append(table_name)
        print(f"  ✓ Table: {table_name}")
    
    # Show views
    print(f"\n### VIEWS IN {database}.{schema} ###")
    cursor.execute(f"SHOW VIEWS IN {database}.{schema}")
    views = cursor.fetchall()
    
    view_list = []
    for view in views:
        view_name = view[1]
        view_list.append(view_name)
        print(f"  ✓ View: {view_name}")
    
    # Analyze each object
    all_objects = table_list + view_list
    
    print("\n" + "=" * 60)
    print("ANALYZING DATA STRUCTURES")
    print("=" * 60)
    
    for obj_name in all_objects:
        print(f"\n{'=' * 60}")
        print(f"OBJECT: {obj_name}")
        print(f"{'=' * 60}")
        
        # Get structure
        try:
            cursor.execute(f"DESCRIBE TABLE {database}.{schema}.{obj_name}")
            columns = cursor.fetchall()
            print(f"\n  Columns ({len(columns)} total):")
            for col in columns:
                col_name = col[0]
                col_type = col[1]
                nullable = col[3]
                print(f"    - {col_name:30} {col_type:20} {'NULL' if nullable == 'Y' else 'NOT NULL'}")
        except Exception as e:
            print(f"  ✗ Error describing {obj_name}: {e}")
            continue
        
        # Get row count
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {database}.{schema}.{obj_name}")
            row_count = cursor.fetchone()[0]
            print(f"\n  Total Rows: {row_count:,}")
        except Exception as e:
            print(f"  ✗ Error counting rows: {e}")
        
        # Get sample data
        print(f"\n  Sample Data (first 3 rows):")
        try:
            cursor.execute(f"SELECT * FROM {database}.{schema}.{obj_name} LIMIT 3")
            rows = cursor.fetchall()
            if rows:
                for i, row in enumerate(rows, 1):
                    print(f"    Row {i}: {row[:5]}..." if len(row) > 5 else f"    Row {i}: {row}")
            else:
                print("    (No data)")
        except Exception as e:
            print(f"  ✗ Error querying sample data: {e}")
    
    # Test specific queries for traffic analytics
    print("\n" + "=" * 60)
    print("TESTING TRAFFIC ANALYTICS QUERIES")
    print("=" * 60)
    
    test_queries = [
        {
            "name": "Check NYC Traffic table structure",
            "sql": "SELECT * FROM DEMO.DEMO.NYCTRAFFIC LIMIT 5"
        },
        {
            "name": "Borough summary",
            "sql": """
                SELECT BOROUGH, COUNT(*) as count 
                FROM DEMO.DEMO.NYCTRAFFIC 
                WHERE BOROUGH IS NOT NULL 
                GROUP BY BOROUGH 
                ORDER BY count DESC
            """
        },
        {
            "name": "Traffic cameras view",
            "sql": "SELECT * FROM DEMO.DEMO.VWNYCTRAFFIC LIMIT 3"
        },
        {
            "name": "Service alerts",
            "sql": "SELECT * FROM DEMO.DEMO.SERVICEALERTS LIMIT 3"
        }
    ]
    
    for query_info in test_queries:
        print(f"\n### {query_info['name']} ###")
        try:
            cursor.execute(query_info['sql'])
            results = cursor.fetchall()
            print(f"  ✓ Query successful! Returned {len(results)} rows")
            if results:
                print(f"  Sample: {results[0]}")
        except Exception as e:
            print(f"  ✗ Query failed: {e}")
    
    cursor.close()
    conn.close()
    
    print("\n" + "=" * 60)
    print("EXPLORATION COMPLETE")
    print("=" * 60)
    
except Exception as e:
    print(f"\n✗ Error during exploration: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

