"""
Data Transformer Module
Cleans and standardizes existing soft power data
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

class DataTransformer:
    """Transform and clean soft power data"""
    
    # ISO country codes mapping
    ISO_CODES = {
        'Argentina': 'ARG',
        'Australia': 'AUS',
        'Brazil': 'BRA',
        'Canada': 'CAN',
        'China': 'CHN',
        'France': 'FRA',
        'Germany': 'DEU',
        'India': 'IND',
        'Indonesia': 'IDN',
        'Italy': 'ITA',
        'Japan': 'JPN',
        'Mexico': 'MEX',
        'Russia': 'RUS',
        'Saudi Arabia': 'SAU',
        'South Africa': 'ZAF',
        'South Korea': 'KOR',
        'Turkey': 'TUR',
        'United Kingdom': 'GBR',
        'USA': 'USA',
        'EU': 'EU',
        'Kenya': 'KEN',
        'Nigeria': 'NGA',
        'Portugal': 'PRT',
        'Spain': 'ESP',
        'UAE': 'ARE'
    }
    
    # Region mapping
    REGIONS = {
        'Argentina': 'Latin America',
        'Brazil': 'Latin America',
        'Mexico': 'Latin America',
        'USA': 'North America',
        'Canada': 'North America',
        'China': 'Asia Pacific',
        'India': 'Asia Pacific',
        'Indonesia': 'Asia Pacific',
        'Japan': 'Asia Pacific',
        'South Korea': 'Asia Pacific',
        'Australia': 'Asia Pacific',
        'France': 'Europe',
        'Germany': 'Europe',
        'Italy': 'Europe',
        'Spain': 'Europe',
        'Portugal': 'Europe',
        'United Kingdom': 'Europe',
        'EU': 'Europe',
        'Russia': 'Europe/Asia',
        'Turkey': 'Europe/Middle East',
        'Saudi Arabia': 'Middle East',
        'UAE': 'Middle East',
        'South Africa': 'Africa',
        'Kenya': 'Africa',
        'Nigeria': 'Africa'
    }
    
    def __init__(self, master_file: str = "Master Data Set/Master Data Set.csv"):
        """Initialize with master dataset"""
        self.master_file = master_file
        self.df = None
        self.issues_log = []
        
    def load_data(self) -> pd.DataFrame:
        """Load the master dataset"""
        self.df = pd.read_csv(self.master_file)
        print(f"Loaded {len(self.df)} rows from master dataset")
        return self.df
    
    def fix_years(self) -> None:
        """Fix obvious year errors"""
        if self.df is None:
            self.load_data()
        
        # Convert year column to numeric first
        self.df['year'] = pd.to_numeric(self.df['year'], errors='coerce')
        
        # Log issues
        bad_years = self.df[(self.df['year'] < 2000) | (self.df['year'] > 2025) | self.df['year'].isna()]
        if len(bad_years) > 0:
            print(f"Found {len(bad_years)} rows with invalid years")
            for _, row in bad_years.iterrows():
                self.issues_log.append({
                    'issue': 'invalid_year',
                    'country': row.get('country', 'Unknown'),
                    'metric': row.get('metric', 'Unknown'),
                    'year': row.get('year', 'NaN'),
                    'action': 'set_to_2024'
                })
        
        # Fix: Set invalid years to 2024 (current year)
        self.df.loc[(self.df['year'] < 2000) | (self.df['year'] > 2025) | self.df['year'].isna(), 'year'] = 2024
        
        print(f"Fixed {len(bad_years)} year issues")
    
    def standardize_categories(self) -> None:
        """Standardize category names to lowercase"""
        if self.df is None:
            self.load_data()
        
        # Count issues
        uppercase_cats = self.df[self.df['category'].str.isupper()]
        print(f"Found {len(uppercase_cats)} rows with uppercase categories")
        
        # Fix: Convert all to lowercase
        self.df['category'] = self.df['category'].str.lower()
        
        # Standardize subcategories too
        if 'subcategory' in self.df.columns:
            self.df['subcategory'] = self.df['subcategory'].str.lower()
        
        print("Standardized all categories to lowercase")
    
    def add_iso_codes(self) -> None:
        """Add ISO country codes and regions"""
        if self.df is None:
            self.load_data()
        
        # Add ISO codes
        self.df['iso_code'] = self.df['country'].map(self.ISO_CODES)
        
        # Add regions
        self.df['region'] = self.df['country'].map(self.REGIONS)
        
        # Check for missing mappings
        missing_iso = self.df[self.df['iso_code'].isna()]['country'].unique()
        if len(missing_iso) > 0:
            print(f"Warning: No ISO code for: {missing_iso}")
        
        print(f"Added ISO codes and regions for {self.df['iso_code'].notna().sum()} rows")
    
    def validate_values(self) -> pd.DataFrame:
        """Validate and flag problematic values"""
        if self.df is None:
            self.load_data()
        
        # Flag TBD/missing values
        problematic_values = ['TBD', 'N/A', 'None', '', np.nan]
        
        def check_value(val):
            if pd.isna(val):
                return 'missing'
            val_str = str(val).strip().upper()
            if val_str in ['TBD', 'N/A', 'NONE', '']:
                return 'needs_collection'
            return 'valid'
        
        self.df['value_status'] = self.df['raw_value'].apply(check_value)
        
        # Count issues
        status_counts = self.df['value_status'].value_counts()
        print("\nValue validation results:")
        for status, count in status_counts.items():
            print(f"  {status}: {count} rows")
        
        return self.df
    
    def add_completeness_score(self) -> None:
        """Calculate completeness score per country"""
        if self.df is None:
            self.load_data()
        
        # Calculate completeness by country
        completeness = []
        for country in self.df['country'].unique():
            country_data = self.df[self.df['country'] == country]
            total = len(country_data)
            valid = len(country_data[country_data.get('value_status', 'valid') == 'valid'])
            score = (valid / total * 100) if total > 0 else 0
            
            completeness.append({
                'country': country,
                'total_metrics': total,
                'valid_metrics': valid,
                'completeness_score': round(score, 1)
            })
        
        self.completeness_df = pd.DataFrame(completeness)
        print(f"\nCompleteness scores calculated for {len(completeness)} countries")
        print(self.completeness_df.sort_values('completeness_score', ascending=False).head(10))
    
    def transform_all(self) -> pd.DataFrame:
        """Run all transformations"""
        print("=" * 60)
        print("STARTING DATA TRANSFORMATION")
        print("=" * 60)
        
        # Load data
        self.load_data()
        print(f"\nOriginal: {len(self.df)} rows, {self.df['country'].nunique()} countries")
        
        # Run transformations
        print("\n1. Fixing years...")
        self.fix_years()
        
        print("\n2. Standardizing categories...")
        self.standardize_categories()
        
        print("\n3. Adding ISO codes...")
        self.add_iso_codes()
        
        print("\n4. Validating values...")
        self.validate_values()
        
        print("\n5. Calculating completeness...")
        self.add_completeness_score()
        
        print("\n" + "=" * 60)
        print("TRANSFORMATION COMPLETE")
        print("=" * 60)
        
        return self.df
    
    def save_transformed(self, output_file: str = None) -> str:
        """Save transformed data"""
        if output_file is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"transformed_data_{timestamp}.csv"
        
        self.df.to_csv(output_file, index=False)
        print(f"\nSaved transformed data to: {output_file}")
        
        # Save issues log
        if self.issues_log:
            issues_file = output_file.replace('.csv', '_issues.json')
            import json
            with open(issues_file, 'w') as f:
                json.dump(self.issues_log, f, indent=2)
            print(f"Saved issues log to: {issues_file}")
        
        return output_file
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics"""
        if self.df is None:
            self.load_data()
        
        stats = {
            'total_rows': len(self.df),
            'countries': self.df['country'].nunique(),
            'categories': self.df['category'].value_counts().to_dict(),
            'year_range': f"{self.df['year'].min()}-{self.df['year'].max()}",
            'missing_values': self.df['raw_value'].isna().sum(),
            'needs_collection': len(self.df[self.df.get('value_status', '') == 'needs_collection'])
        }
        
        return stats


def quick_transform():
    """Quick function to run transformation"""
    transformer = DataTransformer()
    
    # Run all transformations
    df = transformer.transform_all()
    
    # Save results
    output_file = transformer.save_transformed()
    
    # Show summary
    stats = transformer.get_summary_stats()
    print("\nFinal Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    return output_file


if __name__ == "__main__":
    quick_transform()