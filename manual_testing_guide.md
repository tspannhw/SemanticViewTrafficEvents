# Manual Testing Guide for Semantic Model

## Prerequisites

Before testing the semantic model, ensure you have:

1. ✅ Snowflake account access
2. ✅ Access to DEMO database and DEMO schema
3. ✅ Appropriate permissions to query tables
4. ✅ Snowflake CLI (snowsql) or web interface access

## Testing Approach

Since direct Snowflake connectivity via SSO was not available during development, this guide provides instructions for manual testing once connectivity is established.

## Step 1: Validate Table Access

First, verify you can access the three required tables:

```sql
-- Test 1: Check NYCTRAFFIC table exists and has data
SELECT COUNT(*) as total_rows FROM DEMO.DEMO.NYCTRAFFIC;

-- Test 2: Check VWNYCTRAFFIC view exists and has data  
SELECT COUNT(*) as total_rows FROM DEMO.DEMO.VWNYCTRAFFIC;

-- Test 3: Check SERVICEALERTS table exists and has data
SELECT COUNT(*) as total_rows FROM DEMO.DEMO.SERVICEALERTS;
```

**Expected Results:**
- All three queries should return a count > 0
- If any query fails, verify table names and permissions

## Step 2: Verify Table Structures

Confirm the column names match the semantic model:

```sql
-- Verify NYCTRAFFIC structure
DESCRIBE TABLE DEMO.DEMO.NYCTRAFFIC;
-- Expected columns: ID, LINK_NAME, BOROUGH, STATUS, LINK_ID, OWNER, 
--                   TRANSCOM_ID, DATA_AS_OF, SPEED, TRAVEL_TIME

-- Verify VWNYCTRAFFIC structure
DESCRIBE TABLE DEMO.DEMO.VWNYCTRAFFIC;
-- Expected columns: VIDEONAME, ROADWAYNAME, DIRECTIONOFTRAVEL, FILENAME,
--                   LATITUDE, LONGITUDE

-- Verify SERVICEALERTS structure
DESCRIBE TABLE DEMO.DEMO.SERVICEALERTS;
-- Expected columns: UUID, ALERTTEXT, DESCRIPTIONTEXT, ROUTEID, CAUSE, EFFECT,
--                   ACTIVEPERIODSTART, ACTIVEPERIODEND, TS
```

**Expected Results:**
- All columns referenced in semantic model should exist
- Data types should be compatible (VARCHAR, FLOAT, etc.)

## Step 3: Test Data Type Casting

Verify that SPEED and TRAVEL_TIME can be cast to FLOAT:

```sql
-- Test casting SPEED to FLOAT
SELECT 
  SPEED as original_value,
  CAST(SPEED AS FLOAT) as casted_value,
  TYPEOF(SPEED) as original_type,
  TYPEOF(CAST(SPEED AS FLOAT)) as casted_type
FROM DEMO.DEMO.NYCTRAFFIC
WHERE SPEED IS NOT NULL
LIMIT 5;

-- Test casting TRAVEL_TIME to FLOAT
SELECT 
  TRAVEL_TIME as original_value,
  CAST(TRAVEL_TIME AS FLOAT) as casted_value
FROM DEMO.DEMO.NYCTRAFFIC
WHERE TRAVEL_TIME IS NOT NULL
LIMIT 5;
```

**Expected Results:**
- Casting should succeed without errors
- Casted values should be valid numbers

## Step 4: Execute Verified Queries

Run each of the 7 verified queries from the semantic model:

### Query 1: Events in Manhattan

```sql
SELECT 
  LINK_NAME,
  BOROUGH,
  CAST(SPEED AS FLOAT) as SPEED,
  CAST(TRAVEL_TIME AS FLOAT) as TRAVEL_TIME,
  STATUS
FROM DEMO.DEMO.NYCTRAFFIC
WHERE BOROUGH = 'Manhattan'
  AND SPEED IS NOT NULL
ORDER BY CAST(SPEED AS FLOAT) ASC
LIMIT 100;
```

**Expected:** Should return up to 100 Manhattan traffic events

### Query 2: Slow Traffic (< 20 mph)

```sql
SELECT 
  LINK_NAME,
  BOROUGH,
  CAST(SPEED AS FLOAT) as SPEED_MPH,
  CAST(TRAVEL_TIME AS FLOAT) as TRAVEL_TIME_SEC,
  STATUS
FROM DEMO.DEMO.NYCTRAFFIC
WHERE CAST(SPEED AS FLOAT) > 0 
  AND CAST(SPEED AS FLOAT) < 20
ORDER BY SPEED_MPH ASC
LIMIT 100;
```

**Expected:** Should return segments with speeds between 0-20 mph

### Query 3: Traffic Stats by Borough

```sql
SELECT 
  BOROUGH,
  COUNT(*) as TOTAL_EVENTS,
  AVG(CAST(SPEED AS FLOAT)) as AVG_SPEED_MPH,
  AVG(CAST(TRAVEL_TIME AS FLOAT)) as AVG_TRAVEL_TIME_SEC,
  MIN(CAST(SPEED AS FLOAT)) as MIN_SPEED_MPH,
  MAX(CAST(SPEED AS FLOAT)) as MAX_SPEED_MPH
FROM DEMO.DEMO.NYCTRAFFIC
WHERE CAST(SPEED AS FLOAT) > 0
  AND BOROUGH IS NOT NULL
GROUP BY BOROUGH
ORDER BY AVG_SPEED_MPH ASC;
```

**Expected:** Should return 5 rows (one per borough) with statistics

### Query 4: Traffic Cameras in Manhattan

```sql
SELECT 
  VIDEONAME,
  ROADWAYNAME,
  LATITUDE,
  LONGITUDE,
  DIRECTIONOFTRAVEL
FROM DEMO.DEMO.VWNYCTRAFFIC
WHERE ROADWAYNAME ILIKE '%New York%'
   OR ROADWAYNAME ILIKE '%Manhattan%'
ORDER BY VIDEONAME
LIMIT 100;
```

**Expected:** Should return cameras in Manhattan/New York County

### Query 5: Recent Service Alerts

```sql
SELECT 
  ALERTTEXT,
  DESCRIPTIONTEXT,
  ROUTEID,
  CAUSE,
  EFFECT,
  ACTIVEPERIODSTART,
  ACTIVEPERIODEND
FROM DEMO.DEMO.SERVICEALERTS
WHERE ALERTTEXT IS NOT NULL 
  AND ALERTTEXT != ''
ORDER BY TS DESC
LIMIT 50;
```

**Expected:** Should return up to 50 service alerts

### Query 6: Congested Boroughs

```sql
SELECT 
  BOROUGH,
  COUNT(*) as CONGESTED_SEGMENTS,
  AVG(CAST(SPEED AS FLOAT)) as AVG_SPEED_MPH
FROM DEMO.DEMO.NYCTRAFFIC
WHERE CAST(SPEED AS FLOAT) > 0
  AND CAST(SPEED AS FLOAT) < 15
  AND BOROUGH IS NOT NULL
GROUP BY BOROUGH
ORDER BY CONGESTED_SEGMENTS DESC;
```

**Expected:** Should show boroughs ranked by congestion

### Query 7: Specific Street Traffic (Broadway)

```sql
SELECT 
  LINK_NAME,
  BOROUGH,
  CAST(SPEED AS FLOAT) as SPEED_MPH,
  CAST(TRAVEL_TIME AS FLOAT) as TRAVEL_TIME_SEC,
  STATUS,
  DATA_AS_OF
FROM DEMO.DEMO.NYCTRAFFIC
WHERE LINK_NAME ILIKE '%Broadway%'
  AND CAST(SPEED AS FLOAT) > 0
ORDER BY BOROUGH, LINK_NAME
LIMIT 50;
```

**Expected:** Should return Broadway segments with traffic data

## Step 5: Test Edge Cases

### Test 5.1: NULL and Invalid Data Handling

```sql
-- Check for NULL speed values
SELECT COUNT(*) as null_speed_count
FROM DEMO.DEMO.NYCTRAFFIC
WHERE SPEED IS NULL;

-- Check for zero or negative speeds
SELECT COUNT(*) as invalid_speed_count
FROM DEMO.DEMO.NYCTRAFFIC
WHERE CAST(SPEED AS FLOAT) <= 0;

-- Check for NULL boroughs
SELECT COUNT(*) as null_borough_count
FROM DEMO.DEMO.NYCTRAFFIC
WHERE BOROUGH IS NULL OR BOROUGH = '';
```

### Test 5.2: Borough Value Verification

```sql
-- List all distinct borough values
SELECT DISTINCT BOROUGH, COUNT(*) as count
FROM DEMO.DEMO.NYCTRAFFIC
GROUP BY BOROUGH
ORDER BY count DESC;
```

**Expected:** Should see: Manhattan, Brooklyn, Queens, Bronx, Staten Island (and possibly NULL)

### Test 5.3: Status Code Distribution

```sql
-- Check status code distribution
SELECT STATUS, COUNT(*) as count
FROM DEMO.DEMO.NYCTRAFFIC
GROUP BY STATUS
ORDER BY count DESC
LIMIT 10;
```

**Expected:** Should see status codes including '0' (normal) and '-101' (no data)

## Step 6: Test Natural Language Queries

Once the semantic model is loaded into Cortex Analyst, test these natural language queries:

1. **"What traffic events are happening in Manhattan?"**
   - Should execute Query 1 (events_in_manhattan)

2. **"Show me areas with slow traffic"**
   - Should find segments with low speeds

3. **"Which borough has the worst traffic?"**
   - Should compare average speeds across boroughs

4. **"What's the traffic like on Broadway?"**
   - Should search LINK_NAME for Broadway

5. **"Show me traffic cameras in Manhattan"**
   - Should query VWNYCTRAFFIC with Manhattan filter

6. **"What service alerts are there?"**
   - Should query SERVICEALERTS

7. **"What traffic issues are near Princeton?"**
   - Should inform user that data is NYC-only (per instructions)

## Step 7: Validation Checklist

Mark each item when verified:

- [ ] All 3 tables are accessible
- [ ] All column names match semantic model
- [ ] SPEED and TRAVEL_TIME cast to FLOAT successfully
- [ ] All 7 verified queries execute without errors
- [ ] Borough values are valid (5 NYC boroughs)
- [ ] Status codes are present and valid
- [ ] NULL handling works as expected
- [ ] ILIKE pattern matching works for street names
- [ ] Aggregate functions (AVG, COUNT, MIN, MAX) work correctly
- [ ] Natural language queries produce correct SQL

## Troubleshooting

### Issue: Table not found
**Solution:** Verify database and schema names. May need to adjust `database` and `schema` in semantic model.

### Issue: Column not found
**Solution:** Run DESCRIBE TABLE to check actual column names. Update semantic model `expr` fields if needed.

### Issue: Cast errors on SPEED/TRAVEL_TIME
**Solution:** Check data types in Snowflake. May need different casting approach or handle invalid values.

### Issue: No results for borough filters
**Solution:** Check exact borough names in data. May be case-sensitive or have unexpected values.

### Issue: Natural language query fails
**Solution:** Review Cortex Analyst error message. May need to add more synonyms or adjust instructions.

## Test Results Template

Use this template to document test results:

```
Test Date: _____________
Tester: _____________
Snowflake Account: _____________

Table Access Tests:
- [ ] NYCTRAFFIC: ___ rows
- [ ] VWNYCTRAFFIC: ___ rows  
- [ ] SERVICEALERTS: ___ rows

Verified Query Tests:
- [ ] Query 1 (Manhattan events): _____ rows returned
- [ ] Query 2 (Slow traffic): _____ rows returned
- [ ] Query 3 (Borough stats): _____ rows returned
- [ ] Query 4 (Cameras): _____ rows returned
- [ ] Query 5 (Alerts): _____ rows returned
- [ ] Query 6 (Congestion): _____ rows returned
- [ ] Query 7 (Broadway): _____ rows returned

Edge Case Tests:
- [ ] NULL handling: PASS / FAIL
- [ ] Borough values: PASS / FAIL
- [ ] Status codes: PASS / FAIL

Natural Language Tests:
- [ ] Manhattan events: PASS / FAIL
- [ ] Slow traffic: PASS / FAIL
- [ ] Worst borough: PASS / FAIL
- [ ] Broadway traffic: PASS / FAIL
- [ ] Traffic cameras: PASS / FAIL
- [ ] Service alerts: PASS / FAIL
- [ ] Princeton query (should fail gracefully): PASS / FAIL

Issues Found:
_________________________________
_________________________________

Recommendations:
_________________________________
_________________________________
```

## Next Steps After Testing

1. **If all tests pass:** Deploy semantic model to production
2. **If queries need adjustment:** Update verified_queries section in YAML
3. **If column names differ:** Update dimension/measure `expr` fields
4. **If data types differ:** Update `data_type` fields and casting logic
5. **If new synonyms needed:** Add to `synonyms` arrays
6. **If instructions need refinement:** Update `instructions` section

## Automated Testing Script

For automated testing, use the provided `test_queries.sql` file:

```bash
snowsql -f test_queries.sql -o output_format=tsv > test_results.txt
```

This will execute all test queries and save results for review.

