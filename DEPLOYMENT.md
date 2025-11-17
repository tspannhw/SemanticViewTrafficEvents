# Deployment Guide for NYC Traffic Analytics Semantic Model

## Overview

This guide provides step-by-step instructions for deploying the NYC Traffic Analytics semantic model to Snowflake Cortex Analyst.

## Prerequisites

Before deploying, ensure you have:

1. ✅ Snowflake account with Cortex Analyst enabled
2. ✅ Appropriate role and permissions:
   - CREATE STAGE
   - USAGE on database and schema
   - SELECT on DEMO.DEMO.NYCTRAFFIC, VWNYCTRAFFIC, SERVICEALERTS
   - CREATE CORTEX SEARCH SERVICE (or equivalent permission)
3. ✅ Validated semantic model YAML file
4. ✅ Tested queries on sample data

## Deployment Steps

### Step 1: Prepare Semantic Model File

Choose the semantic model version to deploy:

**Recommended:** `traffic_events_semantic_model_v2.yaml`
- ✅ 102 synonyms for better NLP
- ✅ 28 custom instructions
- ✅ 7 verified queries
- ✅ All primary keys defined
- ✅ Comprehensive descriptions

**Legacy:** `traffic_events_semantic_model.yaml`
- Older version with fewer features

### Step 2: Validate Semantic Model

Before deploying, validate the YAML file:

```bash
# Run validation script
python validate_semantic_model.py traffic_events_semantic_model_v2.yaml

# Expected output: "✅ VALIDATION PASSED"
```

If validation fails, review and fix errors before proceeding.

### Step 3: Create Snowflake Stage

Create a stage to store the semantic model file:

```sql
-- Create database and schema if needed
USE DATABASE DEMO;
USE SCHEMA DEMO;

-- Create stage for semantic models
CREATE STAGE IF NOT EXISTS semantic_models
  DIRECTORY = (ENABLE = TRUE)
  COMMENT = 'Stage for Cortex Analyst semantic models';

-- Verify stage creation
SHOW STAGES LIKE 'semantic_models';
```

### Step 4: Upload Semantic Model to Stage

Upload the YAML file using SnowSQL:

```bash
# Using SnowSQL
snowsql -a <account> -u <user> <<EOF
USE DATABASE DEMO;
USE SCHEMA DEMO;
PUT file:///path/to/traffic_events_semantic_model_v2.yaml @semantic_models/
    AUTO_COMPRESS = FALSE
    OVERWRITE = TRUE;
EOF
```

Or using Python:

```python
import snowflake.connector

conn = snowflake.connector.connect(
    account='<account>',
    user='<user>',
    # ... other connection params
)

conn.cursor().execute("USE DATABASE DEMO")
conn.cursor().execute("USE SCHEMA DEMO")
conn.cursor().execute("""
    PUT file:///path/to/traffic_events_semantic_model_v2.yaml
    @semantic_models/
    AUTO_COMPRESS = FALSE
    OVERWRITE = TRUE
""")
```

### Step 5: Verify Upload

Confirm the file was uploaded successfully:

```sql
-- List files in stage
LIST @semantic_models;

-- Expected output should include:
-- semantic_models/traffic_events_semantic_model_v2.yaml
```

### Step 6: Create Cortex Analyst Service

**Note:** Syntax may vary based on Snowflake version. Check latest documentation.

```sql
-- Create Cortex Analyst service
CREATE OR REPLACE CORTEX SEARCH SERVICE nyc_traffic_analyst
  ON traffic_events_semantic_model_v2.yaml
  WAREHOUSE = COMPUTE_WH
  TARGET_LAG = '1 minute'
  AS SELECT content
  FROM @semantic_models/traffic_events_semantic_model_v2.yaml;
```

Alternative syntax (if above doesn't work):

```sql
-- Create analyst with semantic model reference
CREATE OR REPLACE CORTEX ANALYST nyc_traffic_analyst
  SEMANTIC_MODEL = '@semantic_models/traffic_events_semantic_model_v2.yaml'
  WAREHOUSE = 'COMPUTE_WH';
```

### Step 7: Grant Permissions

Grant appropriate users access to the Cortex Analyst service:

```sql
-- Grant usage to specific role
GRANT USAGE ON CORTEX ANALYST nyc_traffic_analyst TO ROLE analyst_role;

-- Or grant to specific user
GRANT USAGE ON CORTEX ANALYST nyc_traffic_analyst TO USER john_doe;
```

### Step 8: Test Deployment

Test the deployed semantic model with simple queries:

#### Option A: Using Snowflake Web UI

1. Navigate to Snowflake web interface
2. Go to Cortex Analyst section
3. Select `nyc_traffic_analyst` service
4. Enter test query: "What traffic events are happening in Manhattan?"
5. Verify SQL is generated and results are returned

#### Option B: Using Python SDK

```python
from snowflake.cortex import Analyst
import snowflake.connector

# Connect to Snowflake
conn = snowflake.connector.connect(
    account='<account>',
    user='<user>',
    # ... connection params
)

# Initialize Analyst
analyst = Analyst(conn, service_name='nyc_traffic_analyst')

# Test queries
test_queries = [
    "What traffic events are happening in Manhattan?",
    "Show me areas with slow traffic",
    "Which borough has the worst traffic?",
    "What are recent service alerts?"
]

for query in test_queries:
    print(f"\nQuery: {query}")
    try:
        response = analyst.ask(query)
        print(f"Generated SQL: {response.sql}")
        print(f"Results: {len(response.results)} rows")
    except Exception as e:
        print(f"Error: {e}")
```

#### Option C: Using REST API

```bash
# Get authentication token
# (method depends on your Snowflake setup)

# Make REST API call
curl -X POST https://<account>.snowflakecomputing.com/api/v2/cortex/analyst \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "service": "nyc_traffic_analyst",
    "query": "What traffic events are happening in Manhattan?"
  }'
```

### Step 9: Verify All Test Queries

Run all 7 verified queries through Cortex Analyst:

1. ✅ "What traffic events are happening in Manhattan?"
2. ✅ "Show me areas with slow traffic under 20 mph"
3. ✅ "What are the traffic statistics by borough?"
4. ✅ "Show me traffic cameras in Manhattan"
5. ✅ "What are recent transit service alerts?"
6. ✅ "Which boroughs have the most congested roads?"
7. ✅ "What is the traffic like on Broadway?"

For each query, verify:
- SQL is generated correctly
- Query uses fully qualified table names
- Results are returned
- Results make sense

### Step 10: Load Testing (Optional)

For production deployments, perform load testing:

```python
import concurrent.futures
import time

def test_query(query_num):
    analyst = Analyst(conn, service_name='nyc_traffic_analyst')
    start = time.time()
    response = analyst.ask("Show me Manhattan traffic")
    elapsed = time.time() - start
    return query_num, elapsed, len(response.results)

# Test with 10 concurrent queries
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(test_query, i) for i in range(10)]
    for future in concurrent.futures.as_completed(futures):
        query_num, elapsed, rows = future.result()
        print(f"Query {query_num}: {elapsed:.2f}s, {rows} rows")
```

## Post-Deployment Configuration

### Monitoring

Set up monitoring for the Cortex Analyst service:

```sql
-- Check service status
SHOW CORTEX ANALYST SERVICES LIKE 'nyc_traffic_analyst';

-- View query history
SELECT *
FROM TABLE(INFORMATION_SCHEMA.CORTEX_ANALYST_QUERY_HISTORY(
    SERVICE_NAME => 'nyc_traffic_analyst'
))
ORDER BY query_time DESC
LIMIT 100;
```

### Updating the Model

To update the semantic model after deployment:

```bash
# 1. Update the YAML file locally
# 2. Validate the changes
python validate_semantic_model.py traffic_events_semantic_model_v2.yaml

# 3. Upload new version with timestamp
snowsql -a <account> -u <user> <<EOF
USE DATABASE DEMO;
USE SCHEMA DEMO;
PUT file:///path/to/traffic_events_semantic_model_v2.yaml 
    @semantic_models/traffic_events_semantic_model_v2_$(date +%Y%m%d).yaml
    AUTO_COMPRESS = FALSE;
EOF

# 4. Update Cortex Analyst service to use new file
# (syntax varies - check Snowflake docs)
ALTER CORTEX ANALYST nyc_traffic_analyst
  SET SEMANTIC_MODEL = '@semantic_models/traffic_events_semantic_model_v2_20250113.yaml';

# 5. Test updated service
# Run test queries to verify changes
```

### Rollback Procedure

If issues are found after deployment:

```sql
-- Option 1: Point to previous version
ALTER CORTEX ANALYST nyc_traffic_analyst
  SET SEMANTIC_MODEL = '@semantic_models/traffic_events_semantic_model_v2_previous.yaml';

-- Option 2: Drop and recreate with old version
DROP CORTEX ANALYST IF EXISTS nyc_traffic_analyst;

CREATE CORTEX ANALYST nyc_traffic_analyst
  SEMANTIC_MODEL = '@semantic_models/traffic_events_semantic_model_v2_backup.yaml'
  WAREHOUSE = 'COMPUTE_WH';
```

## Common Deployment Issues

### Issue 1: Stage Not Found

**Error:** `Stage 'semantic_models' does not exist`

**Solution:**
```sql
CREATE STAGE semantic_models;
GRANT READ ON STAGE semantic_models TO ROLE analyst_role;
```

### Issue 2: Permission Denied

**Error:** `Insufficient privileges to operate on database 'DEMO'`

**Solution:**
```sql
-- Grant required permissions
GRANT USAGE ON DATABASE DEMO TO ROLE analyst_role;
GRANT USAGE ON SCHEMA DEMO.DEMO TO ROLE analyst_role;
GRANT SELECT ON ALL TABLES IN SCHEMA DEMO.DEMO TO ROLE analyst_role;
```

### Issue 3: Table Not Found

**Error:** `Object 'DEMO.DEMO.NYCTRAFFIC' does not exist`

**Solution:**
- Verify table names with `SHOW TABLES IN DEMO.DEMO`
- Update semantic model YAML if table names differ
- Ensure tables are not in different database/schema

### Issue 4: YAML Parsing Error

**Error:** `Invalid YAML format in semantic model`

**Solution:**
- Run validation: `python validate_semantic_model.py ...`
- Check for indentation errors (use spaces, not tabs)
- Ensure all quotes are matched
- Validate YAML syntax online: yamllint.com

### Issue 5: Cortex Analyst Feature Not Available

**Error:** `Cortex Analyst is not enabled for this account`

**Solution:**
- Contact Snowflake support to enable Cortex Analyst
- Verify your Snowflake edition supports this feature
- Check billing and feature flags

## Maintenance Checklist

Perform these tasks regularly:

**Weekly:**
- [ ] Review query performance metrics
- [ ] Check for failed queries
- [ ] Monitor result quality

**Monthly:**
- [ ] Review user feedback
- [ ] Update synonyms based on common queries
- [ ] Test new edge cases
- [ ] Update verified queries if needed

**Quarterly:**
- [ ] Full semantic model review
- [ ] Add new instructions based on patterns
- [ ] Performance optimization
- [ ] Documentation updates

## Success Criteria

Deployment is successful when:

1. ✅ All 7 verified queries work correctly
2. ✅ Natural language queries generate valid SQL
3. ✅ Query response time < 5 seconds
4. ✅ Result accuracy > 95%
5. ✅ No permission errors
6. ✅ Users can successfully interact with the service
7. ✅ Monitoring is in place

## Support Resources

- **Snowflake Documentation:** https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst
- **Semantic Model Spec:** https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst/semantic-model-spec
- **Internal Documentation:** See README.md and manual_testing_guide.md
- **Validation Tool:** Run `python validate_semantic_model.py` for syntax checks

## Contact

For deployment issues or questions:
- Review this deployment guide
- Check manual_testing_guide.md for testing procedures
- Consult Snowflake Cortex Analyst documentation
- Contact your Snowflake account representative

---

**Version:** 1.0  
**Last Updated:** 2025-01-13  
**Status:** Production Ready

