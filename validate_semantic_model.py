#!/usr/bin/env python3
"""
Semantic Model Validator for Snowflake Cortex Analyst
Validates YAML semantic model files against specification requirements
"""

import yaml
import sys
from pathlib import Path
from typing import Dict, List, Any, Set

class SemanticModelValidator:
    def __init__(self, yaml_file: str):
        self.yaml_file = yaml_file
        self.errors = []
        self.warnings = []
        self.info = []
        self.model = None
        
    def validate(self) -> bool:
        """Run all validation checks"""
        print(f"{'='*70}")
        print(f"VALIDATING SEMANTIC MODEL: {self.yaml_file}")
        print(f"{'='*70}\n")
        
        # Load YAML
        if not self._load_yaml():
            return False
            
        # Run validation checks
        self._validate_structure()
        self._validate_tables()
        self._validate_primary_keys()
        self._validate_dimensions()
        self._validate_measures()
        self._validate_relationships()
        self._validate_verified_queries()
        self._validate_instructions()
        self._validate_data_types()
        self._check_best_practices()
        
        # Print results
        self._print_results()
        
        return len(self.errors) == 0
    
    def _load_yaml(self) -> bool:
        """Load and parse YAML file"""
        try:
            with open(self.yaml_file, 'r') as f:
                self.model = yaml.safe_load(f)
            self.info.append(f"✓ Successfully loaded YAML file")
            return True
        except yaml.YAMLError as e:
            self.errors.append(f"✗ YAML parsing error: {e}")
            return False
        except FileNotFoundError:
            self.errors.append(f"✗ File not found: {self.yaml_file}")
            return False
    
    def _validate_structure(self):
        """Validate top-level structure"""
        required_fields = ['name', 'tables']
        
        for field in required_fields:
            if field not in self.model:
                self.errors.append(f"✗ Missing required field: {field}")
            else:
                self.info.append(f"✓ Found required field: {field}")
        
        if 'description' in self.model:
            self.info.append(f"✓ Description provided: {self.model['description'][:60]}...")
        else:
            self.warnings.append(f"⚠ No description provided (recommended)")
    
    def _validate_tables(self):
        """Validate table definitions"""
        if 'tables' not in self.model:
            return
            
        tables = self.model['tables']
        if not isinstance(tables, list) or len(tables) == 0:
            self.errors.append("✗ 'tables' must be a non-empty list")
            return
        
        self.info.append(f"✓ Found {len(tables)} table(s)")
        
        for i, table in enumerate(tables):
            self._validate_table(table, i)
    
    def _validate_table(self, table: Dict, index: int):
        """Validate individual table"""
        table_name = table.get('name', f'table_{index}')
        
        # Required fields
        required = ['name', 'base_table']
        for field in required:
            if field not in table:
                self.errors.append(f"✗ Table '{table_name}': Missing required field '{field}'")
        
        # Base table structure
        if 'base_table' in table:
            base = table['base_table']
            required_base = ['database', 'schema', 'table']
            for field in required_base:
                if field not in base:
                    self.errors.append(f"✗ Table '{table_name}': Missing base_table.{field}")
                else:
                    self.info.append(f"✓ Table '{table_name}': Fully qualified name {base.get('database')}.{base.get('schema')}.{base.get('table')}")
        
        # Check for dimensions or measures
        has_dimensions = 'dimensions' in table and len(table['dimensions']) > 0
        has_measures = 'measures' in table and len(table['measures']) > 0
        
        if not has_dimensions and not has_measures:
            self.errors.append(f"✗ Table '{table_name}': Must have at least dimensions or measures")
        else:
            if has_dimensions:
                self.info.append(f"✓ Table '{table_name}': {len(table['dimensions'])} dimension(s)")
            if has_measures:
                self.info.append(f"✓ Table '{table_name}': {len(table['measures'])} measure(s)")
    
    def _validate_primary_keys(self):
        """Validate primary keys for tables"""
        if 'tables' not in self.model:
            return
        
        tables_with_pk = 0
        tables_without_pk = 0
        
        for table in self.model['tables']:
            table_name = table.get('name', 'unknown')
            
            if 'primary_key' in table:
                pk = table['primary_key']
                if 'columns' not in pk:
                    self.errors.append(f"✗ Table '{table_name}': primary_key missing 'columns' field")
                elif not isinstance(pk['columns'], list) or len(pk['columns']) == 0:
                    self.errors.append(f"✗ Table '{table_name}': primary_key.columns must be non-empty list")
                else:
                    tables_with_pk += 1
                    self.info.append(f"✓ Table '{table_name}': Primary key defined on {pk['columns']}")
            else:
                tables_without_pk += 1
                self.warnings.append(f"⚠ Table '{table_name}': No primary key defined (required for relationships)")
        
        if tables_with_pk > 0:
            self.info.append(f"✓ {tables_with_pk}/{len(self.model['tables'])} tables have primary keys")
    
    def _validate_dimensions(self):
        """Validate dimension definitions"""
        if 'tables' not in self.model:
            return
        
        for table in self.model['tables']:
            table_name = table.get('name', 'unknown')
            
            if 'dimensions' not in table:
                continue
            
            dimension_names = set()
            for dim in table['dimensions']:
                # Required fields
                required = ['name', 'expr', 'data_type']
                for field in required:
                    if field not in dim:
                        self.errors.append(f"✗ Table '{table_name}', dimension '{dim.get('name', '?')}': Missing '{field}'")
                
                # Check for duplicates
                dim_name = dim.get('name')
                if dim_name in dimension_names:
                    self.errors.append(f"✗ Table '{table_name}': Duplicate dimension name '{dim_name}'")
                dimension_names.add(dim_name)
                
                # Check for description (recommended)
                if 'description' not in dim:
                    self.warnings.append(f"⚠ Table '{table_name}', dimension '{dim_name}': No description (recommended)")
                
                # Check synonyms
                if 'synonyms' in dim:
                    if isinstance(dim['synonyms'], list):
                        self.info.append(f"✓ Table '{table_name}', dimension '{dim_name}': {len(dim['synonyms'])} synonym(s)")
                    else:
                        self.errors.append(f"✗ Table '{table_name}', dimension '{dim_name}': synonyms must be a list")
    
    def _validate_measures(self):
        """Validate measure definitions"""
        if 'tables' not in self.model:
            return
        
        valid_aggregations = ['sum', 'avg', 'count', 'min', 'max', 'count_distinct']
        
        for table in self.model['tables']:
            table_name = table.get('name', 'unknown')
            
            if 'measures' not in table:
                continue
            
            measure_names = set()
            for measure in table['measures']:
                # Required fields
                required = ['name', 'expr', 'data_type']
                for field in required:
                    if field not in measure:
                        self.errors.append(f"✗ Table '{table_name}', measure '{measure.get('name', '?')}': Missing '{field}'")
                
                # Check for duplicates
                measure_name = measure.get('name')
                if measure_name in measure_names:
                    self.errors.append(f"✗ Table '{table_name}': Duplicate measure name '{measure_name}'")
                measure_names.add(measure_name)
                
                # Check default_aggregation
                if 'default_aggregation' in measure:
                    agg = measure['default_aggregation']
                    if agg not in valid_aggregations:
                        self.warnings.append(f"⚠ Table '{table_name}', measure '{measure_name}': Unusual aggregation '{agg}' (common: {valid_aggregations})")
                else:
                    self.warnings.append(f"⚠ Table '{table_name}', measure '{measure_name}': No default_aggregation specified")
                
                # Check for description
                if 'description' not in measure:
                    self.warnings.append(f"⚠ Table '{table_name}', measure '{measure_name}': No description (recommended)")
    
    def _validate_relationships(self):
        """Validate relationship definitions"""
        if 'relationships' not in self.model:
            self.info.append("✓ No relationships defined (tables are independent)")
            return
        
        relationships = self.model['relationships']
        
        if not isinstance(relationships, list):
            self.errors.append("✗ 'relationships' must be a list")
            return
        
        if len(relationships) == 0:
            self.info.append("✓ Empty relationships list (tables are independent)")
            return
        
        self.info.append(f"✓ Found {len(relationships)} relationship(s)")
        
        # Get table names with primary keys
        tables_with_pk = {t['name'] for t in self.model.get('tables', []) if 'primary_key' in t}
        
        for i, rel in enumerate(relationships):
            rel_name = rel.get('name', f'relationship_{i}')
            
            # Required fields
            required = ['name', 'left_table', 'right_table', 'relationship_columns', 'join_type', 'relationship_type']
            for field in required:
                if field not in rel:
                    self.errors.append(f"✗ Relationship '{rel_name}': Missing required field '{field}'")
            
            # Validate join_type
            valid_join_types = ['left_outer', 'inner', 'full_outer']
            if 'join_type' in rel and rel['join_type'] not in valid_join_types:
                self.errors.append(f"✗ Relationship '{rel_name}': Invalid join_type '{rel['join_type']}' (must be {valid_join_types})")
            
            # Validate relationship_type
            valid_rel_types = ['many_to_one', 'one_to_one', 'one_to_many', 'many_to_many']
            if 'relationship_type' in rel and rel['relationship_type'] not in valid_rel_types:
                self.errors.append(f"✗ Relationship '{rel_name}': Invalid relationship_type '{rel['relationship_type']}' (must be {valid_rel_types})")
            
            # Check if tables have primary keys
            left_table = rel.get('left_table')
            right_table = rel.get('right_table')
            
            if left_table and left_table not in tables_with_pk:
                self.errors.append(f"✗ Relationship '{rel_name}': Left table '{left_table}' has no primary_key defined")
            
            if right_table and right_table not in tables_with_pk:
                self.errors.append(f"✗ Relationship '{rel_name}': Right table '{right_table}' has no primary_key defined")
            
            # Validate relationship_columns
            if 'relationship_columns' in rel:
                rel_cols = rel['relationship_columns']
                if not isinstance(rel_cols, list) or len(rel_cols) == 0:
                    self.errors.append(f"✗ Relationship '{rel_name}': relationship_columns must be non-empty list")
                else:
                    for col in rel_cols:
                        if 'left_column' not in col or 'right_column' not in col:
                            self.errors.append(f"✗ Relationship '{rel_name}': relationship_columns must have left_column and right_column")
    
    def _validate_verified_queries(self):
        """Validate verified queries"""
        if 'verified_queries' not in self.model:
            self.warnings.append("⚠ No verified_queries defined (recommended to include 3-5 examples)")
            return
        
        queries = self.model['verified_queries']
        if not isinstance(queries, list) or len(queries) == 0:
            self.warnings.append("⚠ verified_queries is empty")
            return
        
        self.info.append(f"✓ Found {len(queries)} verified quer{'ies' if len(queries) != 1 else 'y'}")
        
        for i, query in enumerate(queries):
            query_name = query.get('name', f'query_{i}')
            
            # Required fields
            required = ['name', 'question', 'sql']
            for field in required:
                if field not in query:
                    self.errors.append(f"✗ Verified query '{query_name}': Missing required field '{field}'")
            
            # Check SQL for fully qualified names
            if 'sql' in query:
                sql = query['sql'].upper()
                
                # Check for FROM clauses
                if 'FROM' in sql:
                    # Look for fully qualified names (DATABASE.SCHEMA.TABLE)
                    for table in self.model.get('tables', []):
                        base = table.get('base_table', {})
                        db = base.get('database', '')
                        schema = base.get('schema', '')
                        tbl = base.get('table', '')
                        
                        if db and schema and tbl:
                            fqn = f"{db}.{schema}.{tbl}".upper()
                            if tbl.upper() in sql and fqn not in sql:
                                self.warnings.append(f"⚠ Query '{query_name}': May not use fully qualified table name for {tbl}")
    
    def _validate_instructions(self):
        """Validate custom instructions"""
        if 'instructions' not in self.model:
            self.warnings.append("⚠ No custom instructions defined (recommended for better accuracy)")
            return
        
        instructions = self.model['instructions']
        if not isinstance(instructions, list):
            self.errors.append("✗ 'instructions' must be a list")
            return
        
        if len(instructions) == 0:
            self.warnings.append("⚠ instructions list is empty")
            return
        
        self.info.append(f"✓ Found {len(instructions)} custom instruction(s)")
        
        # Check for good instruction practices
        instruction_text = ' '.join(instructions).lower()
        
        if 'cast' in instruction_text:
            self.info.append("✓ Instructions include data type casting guidance")
        
        if 'fully qualified' in instruction_text:
            self.info.append("✓ Instructions mention fully qualified table names")
        
        if 'limit' in instruction_text:
            self.info.append("✓ Instructions include result limiting guidance")
    
    def _validate_data_types(self):
        """Validate data types"""
        valid_types = ['VARCHAR', 'NUMBER', 'FLOAT', 'INTEGER', 'DATE', 'TIMESTAMP', 'BOOLEAN', 'STRING']
        
        for table in self.model.get('tables', []):
            table_name = table.get('name', 'unknown')
            
            # Check dimensions
            for dim in table.get('dimensions', []):
                dim_name = dim.get('name', '?')
                data_type = dim.get('data_type', '').upper()
                
                if data_type and data_type not in valid_types:
                    self.warnings.append(f"⚠ Table '{table_name}', dimension '{dim_name}': Unusual data_type '{data_type}'")
            
            # Check measures
            for measure in table.get('measures', []):
                measure_name = measure.get('name', '?')
                data_type = measure.get('data_type', '').upper()
                
                if data_type and data_type not in valid_types:
                    self.warnings.append(f"⚠ Table '{table_name}', measure '{measure_name}': Unusual data_type '{data_type}'")
    
    def _check_best_practices(self):
        """Check best practices"""
        # Check for sufficient synonyms
        total_synonyms = 0
        for table in self.model.get('tables', []):
            for dim in table.get('dimensions', []):
                if 'synonyms' in dim:
                    total_synonyms += len(dim['synonyms'])
            for measure in table.get('measures', []):
                if 'synonyms' in measure:
                    total_synonyms += len(measure['synonyms'])
        
        if total_synonyms > 20:
            self.info.append(f"✓ Good synonym coverage: {total_synonyms} total synonyms")
        elif total_synonyms > 0:
            self.warnings.append(f"⚠ Limited synonym coverage: {total_synonyms} synonyms (recommend 20+)")
        else:
            self.warnings.append("⚠ No synonyms defined (recommend adding for better NL understanding)")
        
        # Check for descriptions
        tables_with_desc = sum(1 for t in self.model.get('tables', []) if 'description' in t)
        if tables_with_desc == len(self.model.get('tables', [])):
            self.info.append("✓ All tables have descriptions")
        else:
            self.warnings.append(f"⚠ Only {tables_with_desc}/{len(self.model.get('tables', []))} tables have descriptions")
    
    def _print_results(self):
        """Print validation results"""
        print(f"\n{'='*70}")
        print("VALIDATION RESULTS")
        print(f"{'='*70}\n")
        
        if self.errors:
            print(f"❌ ERRORS ({len(self.errors)}):")
            for error in self.errors:
                print(f"  {error}")
            print()
        
        if self.warnings:
            print(f"⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  {warning}")
            print()
        
        if self.info:
            print(f"ℹ️  INFO ({len(self.info)}):")
            for info in self.info:
                print(f"  {info}")
            print()
        
        print(f"{'='*70}")
        if len(self.errors) == 0:
            print("✅ VALIDATION PASSED - Semantic model is valid!")
        else:
            print(f"❌ VALIDATION FAILED - Found {len(self.errors)} error(s)")
        print(f"{'='*70}\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_semantic_model.py <yaml_file>")
        print("\nExample:")
        print("  python validate_semantic_model.py traffic_events_semantic_model_v2.yaml")
        sys.exit(1)
    
    yaml_file = sys.argv[1]
    
    validator = SemanticModelValidator(yaml_file)
    success = validator.validate()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

