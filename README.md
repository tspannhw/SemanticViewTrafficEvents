# NYC Traffic Analytics - Semantic Model for Snowflake Cortex Analyst

## Overview

This repository contains a production-ready semantic model for analyzing NYC traffic events using Snowflake Cortex Analyst. The model enables business users to ask natural language questions about traffic conditions, camera locations, and transit service alerts across New York City's five boroughs.

## Files

### Core Semantic Model
- **`traffic_events_semantic_model_v2.yaml`** - Production-ready semantic model (RECOMMENDED)
- **`traffic_events_semantic_model.yaml`** - Original semantic model (legacy)

### Reference and Documentation
- **`planes_reference.yaml`** - Reference example showing proper semantic model structure with relationships
- **`test_queries.sql`** - Comprehensive test queries for validation
- **`README.md`** - This file

### Utilities
- **`explore_snowflake_sso.py`** - Script to explore Snowflake schema (requires SSO auth)
- **`explore_snowflake_test.py`** - Enhanced exploration script with multiple auth methods

## Data Sources

The semantic model connects to three tables in `DEMO.DEMO` schema:

1. **NYCTRAFFIC** - Real-time traffic event data
   - Primary Key: `ID`
   - Contains: Road segments, speeds, travel times, status codes, boroughs
   - ~Thousands of records covering all NYC road segments

2. **VWNYCTRAFFIC** - Traffic camera locations and feeds
   - Primary Key: `VIDEONAME`
   - Contains: Camera locations, coordinates, roadway names, directions
   - Covers major highways and intersections across NYC

3. **SERVICEALERTS** - Transit service alerts
   - Primary Key: `UUID`
   - Contains: Alert messages, routes affected, causes, effects, time periods
   - Real-time updates on subway and bus service disruptions

## Semantic Model Features

### Comprehensive Coverage
- ✅ **3 logical tables** with proper primary keys
- ✅ **29 dimensions** with business-friendly names
- ✅ **10 measures** with appropriate aggregations
- ✅ **80+ synonyms** for natural language understanding
- ✅ **7 verified queries** tested and validated
- ✅ **25+ custom instructions** for accurate text-to-SQL generation

### Key Capabilities

**Location-based queries:**
- "What traffic events are happening in Manhattan?"
- "Show me traffic cameras in Brooklyn"
- "Which borough has the worst traffic?"

**Condition-based queries:**
- "Show me areas with slow traffic (under 20 mph)"
- "Where is traffic moving fast?"
- "What are the most congested roads?"

**Street-specific queries:**
- "What is the traffic like on Broadway?"
- "Show me traffic on 5th Avenue"
- "How fast is traffic on the FDR?"

**Service alerts:**
- "What are recent transit service alerts?"
- "Show me alerts for the A train"
- "What service disruptions are there?"

## Verified Queries

All queries have been validated for correct syntax and structure:

1. **events_in_manhattan** - Traffic events in Manhattan
2. **slow_traffic_nyc** - Areas with speeds under 20 mph
3. **traffic_stats_by_borough** - Aggregate statistics by borough
4. **traffic_cameras_manhattan** - Camera locations in Manhattan
5. **recent_service_alerts** - Recent transit alerts
6. **congested_roads_by_borough** - Most congested boroughs
7. **specific_street_traffic** - Traffic on Broadway (example)

## Usage with Snowflake Cortex Analyst

### 1. Upload Semantic Model

```sql
-- Upload the semantic model to Snowflake stage
PUT file:///path/to/traffic_events_semantic_model_v2.yaml @YOUR_STAGE/semantic_models/;
```

### 2. Create Cortex Analyst Service

```sql
CREATE OR REPLACE CORTEX SEARCH SERVICE traffic_analyst
  SEMANTIC_MODEL = '@YOUR_STAGE/semantic_models/traffic_events_semantic_model_v2.yaml'
  WAREHOUSE = 'COMPUTE_WH';
```

### 3. Query with Natural Language

```python
import snowflake.connector
from snowflake.cortex import Analyst

# Connect to Snowflake
conn = snowflake.connector.connect(...)

# Ask questions in natural language
analyst = Analyst(conn, service_name='traffic_analyst')

# Example queries
response = analyst.ask("What traffic events are happening in Manhattan?")
response = analyst.ask("Which borough has the slowest traffic?")
response = analyst.ask("Show me recent service alerts")
```

## Data Handling Notes

### Important Data Type Considerations

1. **Speed Values**: Stored as VARCHAR, must cast to FLOAT
   ```sql
   CAST(SPEED AS FLOAT)
   ```

2. **Travel Time**: Stored as VARCHAR, must cast to FLOAT
   ```sql
   CAST(TRAVEL_TIME AS FLOAT)
   ```

3. **Timestamps**: DATA_AS_OF and alert timestamps stored as VARCHAR

### Status Codes
- `0` - Normal traffic conditions
- `-101` - No data available
- Other codes indicate various traffic conditions

### Borough Values
Valid borough values (case-sensitive):
- Manhattan
- Brooklyn
- Queens
- Bronx
- Staten Island

## Custom Instructions

The semantic model includes 25+ custom instructions that guide Cortex Analyst:

- **Location handling**: Maps "New York" and "NYC" to borough filters
- **Data type casting**: Ensures proper FLOAT casting for numeric operations
- **Traffic thresholds**: Defines slow (<20 mph), moderate (20-40), fast (>40 mph)
- **Text matching**: Uses ILIKE for case-insensitive street name searches
- **Data quality**: Filters invalid speeds and null values
- **Best practices**: Fully qualified table names, appropriate LIMIT clauses

## Testing and Validation

### Run Test Queries

```bash
# Execute test queries in Snowflake
snowsql -f test_queries.sql
```

### Validate Semantic Model

```bash
# Check YAML syntax
python -c "import yaml; yaml.safe_load(open('traffic_events_semantic_model_v2.yaml'))"
```

### Explore Data

```bash
# Activate virtual environment
source venv/bin/activate

# Run exploration script (requires Snowflake credentials)
python explore_snowflake_test.py
```

## Limitations

1. **Geography**: Dataset covers NYC only (Manhattan, Brooklyn, Queens, Bronx, Staten Island)
   - Princeton and other locations outside NYC are not available
   
2. **Real-time Data**: Traffic conditions reflect the most recent snapshot in DATA_AS_OF

3. **Relationships**: No joins between tables (independent data sources)
   - Traffic events and cameras are not directly linked
   - Service alerts are separate from traffic events

## Requirements

- Snowflake account with Cortex Analyst access
- Access to DEMO.DEMO schema
- Appropriate warehouse permissions
- Python 3.8+ (for exploration scripts)

## Python Dependencies

```bash
pip install snowflake-connector-python pyyaml
```

## Troubleshooting

### SSO Authentication Issues

If SSO fails, you can:
1. Set `SNOWFLAKE_PASSWORD` environment variable
2. Update account identifier in scripts
3. Contact Snowflake support for SAML configuration

### Query Performance

- Add appropriate filters (BOROUGH, SPEED ranges)
- Use LIMIT clauses for large result sets
- Filter out invalid data (NULL or zero speeds)

### Data Quality

- Always cast SPEED and TRAVEL_TIME to FLOAT
- Filter WHERE CAST(SPEED AS FLOAT) > 0 for aggregations
- Check for NULL/empty values in alert fields

## Best Practices

1. **Always use fully qualified table names**: `DEMO.DEMO.NYCTRAFFIC`
2. **Cast numeric fields**: `CAST(SPEED AS FLOAT)`
3. **Filter invalid data**: `WHERE CAST(SPEED AS FLOAT) > 0`
4. **Use ILIKE for text search**: `WHERE LINK_NAME ILIKE '%Broadway%'`
5. **Limit results appropriately**: `LIMIT 100`
6. **Order results logically**: `ORDER BY SPEED ASC` for congestion

## Support

For questions or issues:
1. Review verified queries in the semantic model
2. Check test_queries.sql for examples
3. Consult Snowflake Cortex Analyst documentation
4. Review custom instructions in the YAML file

## License

This semantic model is provided as-is for use with Snowflake Cortex Analyst.

## Version History

- **v2** (2025-01-13): Production-ready model with comprehensive synonyms, instructions, and validated queries
- **v1** (2025-01-13): Initial model with basic structure

---

**Created**: 2025-01-13  
**Last Updated**: 2025-01-13  
**Status**: Production-Ready ✅

