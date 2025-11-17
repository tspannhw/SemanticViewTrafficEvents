# Quick Start Guide - NYC Traffic Analytics Semantic Model

## Get Started in 5 Minutes

### Step 1: Validate the Semantic Model (30 seconds)

```bash
cd /Users/tspann/Downloads/code/cursorai/SemanticViewTrafficEvents
source venv/bin/activate
python validate_semantic_model.py traffic_events_semantic_model_v2.yaml
```

**Expected Output:**
```
✅ VALIDATION PASSED - Semantic model is valid!
```

---

### Step 2: Review the Semantic Model (1 minute)

Open `traffic_events_semantic_model_v2.yaml` to see:
- **3 tables:** traffic_events, traffic_cameras, service_alerts
- **21 dimensions:** id, link_name, borough, status, etc.
- **7 measures:** speed, travel_time, event_count, etc.
- **102 synonyms:** for natural language understanding
- **7 verified queries:** ready-to-use examples
- **28 instructions:** for accurate SQL generation

---

### Step 3: Test Snowflake Connection (1 minute)

```bash
# Fix SSO authentication first
# Update account info in explore_snowflake_test.py if needed
python explore_snowflake_test.py
```

**If connection fails:** Set up password authentication:
```bash
export SNOWFLAKE_PASSWORD='your_password'
python explore_snowflake_test.py
```

---

### Step 4: Run Test Queries (2 minutes)

Once connected, execute the test queries:

```bash
# Using SnowSQL
snowsql -a sfsenorthamerica-tspann_aws1 -u tspann -f test_queries.sql

# Or manually run key queries in Snowflake web UI:
```

**Test Query 1 - Manhattan Traffic:**
```sql
SELECT LINK_NAME, BOROUGH, CAST(SPEED AS FLOAT) as SPEED
FROM DEMO.DEMO.NYCTRAFFIC
WHERE BOROUGH = 'Manhattan'
LIMIT 10;
```

**Test Query 2 - Slow Traffic:**
```sql
SELECT BOROUGH, COUNT(*) as count, AVG(CAST(SPEED AS FLOAT)) as avg_speed
FROM DEMO.DEMO.NYCTRAFFIC
WHERE CAST(SPEED AS FLOAT) < 20
GROUP BY BOROUGH;
```

---

### Step 5: Deploy to Cortex Analyst (1 minute)

```sql
-- Connect to Snowflake
USE DATABASE DEMO;
USE SCHEMA DEMO;

-- Create stage
CREATE STAGE IF NOT EXISTS semantic_models;

-- Upload file (using SnowSQL)
PUT file:///path/to/traffic_events_semantic_model_v2.yaml @semantic_models/;

-- Create Cortex Analyst service
CREATE OR REPLACE CORTEX ANALYST nyc_traffic_analyst
  SEMANTIC_MODEL = '@semantic_models/traffic_events_semantic_model_v2.yaml'
  WAREHOUSE = 'COMPUTE_WH';
```

---

## Test Natural Language Queries

Once deployed, try these questions:

1. **"What traffic events are happening in Manhattan?"**
2. **"Show me areas with slow traffic"**
3. **"Which borough has the worst traffic?"**
4. **"What's the traffic like on Broadway?"**
5. **"Show me traffic cameras in Manhattan"**
6. **"What are recent service alerts?"**
7. **"What traffic issues are near Princeton?"** (Should inform NYC-only)

---

## File Reference

| What You Need | Where to Find It |
|---------------|------------------|
| **Production model** | `traffic_events_semantic_model_v2.yaml` |
| **Validation tool** | `python validate_semantic_model.py` |
| **Test queries** | `test_queries.sql` |
| **Full testing guide** | `manual_testing_guide.md` |
| **Deployment steps** | `DEPLOYMENT.md` |
| **Feature comparison** | `COMPARISON.md` |
| **Complete overview** | `README.md` |
| **Project summary** | `PROJECT_SUMMARY.md` |

---

## Troubleshooting Quick Fixes

### Can't connect to Snowflake?
```bash
# Check account name
# Update in explore_snowflake_test.py line 13
account = 'your-account-here'
```

### YAML validation fails?
```bash
# Check Python version
python --version  # Should be 3.8+

# Reinstall PyYAML
pip install pyyaml
```

### Queries return no data?
```sql
-- Check if tables exist
SHOW TABLES IN DEMO.DEMO;

-- Check if data exists
SELECT COUNT(*) FROM DEMO.DEMO.NYCTRAFFIC;
```

### Cortex Analyst not available?
- Contact Snowflake support to enable feature
- Verify your account tier supports Cortex Analyst

---

## What Questions Can I Ask?

### ✅ Supported Questions

**Location-based:**
- "Show me traffic in [Manhattan/Brooklyn/Queens/Bronx/Staten Island]"
- "Which borough has [slowest/fastest/worst/best] traffic?"
- "Compare traffic across boroughs"

**Condition-based:**
- "Where is traffic slow/fast/congested?"
- "Show me roads with speeds under 20 mph"
- "What areas have heavy traffic?"

**Street-specific:**
- "What's the traffic on [street name]?"
- "Show me traffic on Broadway/FDR/5th Avenue"

**Camera-related:**
- "Show me traffic cameras in [location]"
- "Where are cameras located?"
- "List cameras monitoring [direction] traffic"

**Service alerts:**
- "What service alerts are there?"
- "Show me transit disruptions"
- "What's happening on the [route] train?"

### ❌ Not Supported

- **Other locations:** "Traffic in Princeton" (NYC only)
- **Historical queries:** "Traffic last week" (current snapshot only)
- **Predictions:** "Will traffic be bad tomorrow?" (not predictive)

---

## Success Checklist

- [ ] Semantic model validates successfully
- [ ] Can connect to Snowflake
- [ ] Test queries return results
- [ ] NYCTRAFFIC table has data
- [ ] VWNYCTRAFFIC view accessible
- [ ] SERVICEALERTS table accessible
- [ ] Cortex Analyst service created
- [ ] Natural language queries work

---

## Next Steps After Quick Start

1. **Read full documentation:** See `README.md` for details
2. **Run comprehensive tests:** Follow `manual_testing_guide.md`
3. **Deploy to production:** Follow `DEPLOYMENT.md`
4. **Review comparisons:** See `COMPARISON.md` for V1 vs V2
5. **Check project summary:** See `PROJECT_SUMMARY.md`

---

## Need Help?

1. **For validation issues:** Check error messages from `validate_semantic_model.py`
2. **For connection issues:** Review `explore_snowflake_test.py` output
3. **For query issues:** Check `test_queries.sql` examples
4. **For deployment issues:** See `DEPLOYMENT.md` troubleshooting section
5. **For testing procedures:** See `manual_testing_guide.md`

---

## Quick Reference Commands

```bash
# Validation
python validate_semantic_model.py traffic_events_semantic_model_v2.yaml

# Test connection
python explore_snowflake_test.py

# Run tests (when connected)
snowsql -f test_queries.sql

# Check Python environment
source venv/bin/activate
pip list | grep -i snowflake
```

---

**Ready to Deploy?** → See `DEPLOYMENT.md`  
**Need More Details?** → See `README.md`  
**Want to Test First?** → See `manual_testing_guide.md`

---

**Time to Production:** ~15 minutes (after Snowflake connectivity is established)  
**Difficulty:** Easy (if you have Snowflake access)  
**Support Level:** ✅ Production-ready with full documentation

