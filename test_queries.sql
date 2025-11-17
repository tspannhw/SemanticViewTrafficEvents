-- Test Queries for NYC Traffic Analytics Semantic Model
-- These queries validate the semantic model and demonstrate expected functionality
-- All queries use fully qualified table names (DEMO.DEMO.TABLE_NAME)

-- ============================================================
-- VERIFIED QUERY 1: Traffic Events in Manhattan
-- ============================================================
-- Purpose: Show current traffic conditions in Manhattan
-- Expected: List of road segments with speeds and travel times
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

-- ============================================================
-- VERIFIED QUERY 2: Slow Traffic Areas (< 20 mph)
-- ============================================================
-- Purpose: Identify congested areas with slow traffic
-- Expected: Road segments with speeds under 20 mph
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

-- ============================================================
-- VERIFIED QUERY 3: Traffic Statistics by Borough
-- ============================================================
-- Purpose: Compare traffic conditions across NYC boroughs
-- Expected: Aggregated statistics for each borough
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

-- ============================================================
-- VERIFIED QUERY 4: Traffic Cameras in Manhattan
-- ============================================================
-- Purpose: List traffic cameras monitoring Manhattan roads
-- Expected: Camera locations with coordinates and directions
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

-- ============================================================
-- VERIFIED QUERY 5: Recent Service Alerts
-- ============================================================
-- Purpose: Show recent transit service disruptions
-- Expected: List of active or recent service alerts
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

-- ============================================================
-- VERIFIED QUERY 6: Most Congested Boroughs
-- ============================================================
-- Purpose: Identify which boroughs have the most congested roads
-- Expected: Boroughs ranked by number of slow-moving segments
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

-- ============================================================
-- VERIFIED QUERY 7: Traffic on Specific Street (Broadway)
-- ============================================================
-- Purpose: Search for traffic conditions on a specific street
-- Expected: All Broadway segments with current conditions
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

-- ============================================================
-- ADDITIONAL TEST QUERIES
-- ============================================================

-- Test Query: Data Quality Check - Invalid Speed Values
SELECT 
  COUNT(*) as TOTAL_RECORDS,
  COUNT(CASE WHEN SPEED IS NULL THEN 1 END) as NULL_SPEED,
  COUNT(CASE WHEN CAST(SPEED AS FLOAT) <= 0 THEN 1 END) as ZERO_OR_NEGATIVE_SPEED,
  COUNT(CASE WHEN CAST(SPEED AS FLOAT) > 0 THEN 1 END) as VALID_SPEED
FROM DEMO.DEMO.NYCTRAFFIC;

-- Test Query: Borough Distribution
SELECT 
  BOROUGH,
  COUNT(*) as RECORD_COUNT,
  ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as PERCENTAGE
FROM DEMO.DEMO.NYCTRAFFIC
WHERE BOROUGH IS NOT NULL
GROUP BY BOROUGH
ORDER BY RECORD_COUNT DESC;

-- Test Query: Status Code Distribution
SELECT 
  STATUS,
  COUNT(*) as COUNT,
  AVG(CAST(SPEED AS FLOAT)) as AVG_SPEED
FROM DEMO.DEMO.NYCTRAFFIC
WHERE STATUS IS NOT NULL
GROUP BY STATUS
ORDER BY COUNT DESC
LIMIT 20;

-- Test Query: Camera Distribution by Direction
SELECT 
  DIRECTIONOFTRAVEL,
  COUNT(*) as CAMERA_COUNT
FROM DEMO.DEMO.VWNYCTRAFFIC
GROUP BY DIRECTIONOFTRAVEL
ORDER BY CAMERA_COUNT DESC;

-- Test Query: Service Alert Causes
SELECT 
  CAUSE,
  COUNT(*) as ALERT_COUNT
FROM DEMO.DEMO.SERVICEALERTS
WHERE CAUSE IS NOT NULL AND CAUSE != ''
GROUP BY CAUSE
ORDER BY ALERT_COUNT DESC;

-- Test Query: Service Alert Effects
SELECT 
  EFFECT,
  COUNT(*) as ALERT_COUNT
FROM DEMO.DEMO.SERVICEALERTS
WHERE EFFECT IS NOT NULL AND EFFECT != ''
GROUP BY EFFECT
ORDER BY ALERT_COUNT DESC;

-- Test Query: Fast Traffic Areas (> 40 mph)
SELECT 
  LINK_NAME,
  BOROUGH,
  CAST(SPEED AS FLOAT) as SPEED_MPH
FROM DEMO.DEMO.NYCTRAFFIC
WHERE CAST(SPEED AS FLOAT) > 40
ORDER BY SPEED_MPH DESC
LIMIT 50;

-- Test Query: Routes with Most Alerts
SELECT 
  ROUTEID,
  COUNT(*) as ALERT_COUNT,
  COUNT(DISTINCT CAUSE) as DISTINCT_CAUSES
FROM DEMO.DEMO.SERVICEALERTS
WHERE ROUTEID IS NOT NULL AND ROUTEID != ''
GROUP BY ROUTEID
ORDER BY ALERT_COUNT DESC
LIMIT 20;

