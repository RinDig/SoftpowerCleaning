"""
Comprehensive Data Status Report with Full Column and Country Details
Lists ALL column names and shows which countries are missing for each metric
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

def generate_comprehensive_status(excel_file='Soft_Power_Data_2025_v1.0.xlsx', save_report=True):
    """Generate comprehensive status report with all column names and missing countries"""
    
    print("\n" + "="*80)
    print("COMPREHENSIVE DATA STATUS REPORT WITH FULL DETAILS")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    # Check if file exists
    if not Path(excel_file).exists():
        print(f"ERROR: File not found: {excel_file}")
        return
    
    # Load all sheets
    excel = pd.ExcelFile(excel_file)
    
    print(f"\nFile: {excel_file}")
    print(f"Total sheets: {len(excel.sheet_names)}")
    
    # Store for summary
    all_data = {}
    report_lines = []
    
    # Process each sheet
    for sheet_name in excel.sheet_names:
        # Skip methodology sheet
        if 'Index' in sheet_name or 'Methodology' in sheet_name:
            continue
        
        print("\n" + "="*80)
        print(f"SHEET: {sheet_name}")
        print("="*80)
        
        df = pd.read_excel(excel, sheet_name=sheet_name)
        
        # Store sheet data
        sheet_data = {
            'total_rows': len(df),
            'total_cols': len(df.columns),
            'columns': {},
            'countries': []
        }
        
        # Get country list if available
        if 'Country' in df.columns:
            sheet_data['countries'] = df['Country'].dropna().tolist()
        
        # List ALL columns
        print("\n" + "-"*60)
        print("ALL COLUMNS IN THIS SHEET:")
        print("-"*60)
        
        all_columns = df.columns.tolist()
        for i, col in enumerate(all_columns, 1):
            print(f"{i:3}. {col}")
        
        # Analyze each column
        print("\n" + "-"*60)
        print("COLUMN ANALYSIS WITH MISSING COUNTRIES:")
        print("-"*60)
        
        for col in df.columns:
            # Skip identifier columns in detailed analysis
            if col in ['Country', 'ISO Code', 'Region']:
                continue
            
            # Get non-null data
            if 'Country' in df.columns:
                # Get countries with data
                countries_with_data = df[df[col].notna()]['Country'].tolist() if 'Country' in df.columns else []
                countries_missing = df[df[col].isna()]['Country'].tolist() if 'Country' in df.columns else []
                
                # Remove any NaN or empty from lists
                countries_with_data = [c for c in countries_with_data if pd.notna(c) and c != '']
                countries_missing = [c for c in countries_missing if pd.notna(c) and c != '']
            else:
                countries_with_data = []
                countries_missing = []
            
            non_null_count = len(countries_with_data)
            total_countries = len(countries_with_data) + len(countries_missing)
            pct_complete = (non_null_count / total_countries * 100) if total_countries > 0 else 0
            
            # Store column data
            sheet_data['columns'][col] = {
                'has_data': non_null_count,
                'missing': len(countries_missing),
                'pct_complete': pct_complete,
                'countries_with_data': countries_with_data,
                'countries_missing': countries_missing
            }
        
        # Print columns grouped by completeness
        print("\n>>> COMPLETE COLUMNS (>90% filled):")
        complete_cols = [col for col, data in sheet_data['columns'].items() 
                        if data['pct_complete'] > 90]
        if complete_cols:
            for col in complete_cols:
                data = sheet_data['columns'][col]
                print(f"\n  {col}: {data['has_data']}/{data['has_data']+data['missing']} ({data['pct_complete']:.0f}%)")
                if data['countries_missing']:
                    print(f"    Missing only: {', '.join(data['countries_missing'][:5])}")
        else:
            print("  None")
        
        print("\n>>> PARTIAL COLUMNS (10-90% filled):")
        partial_cols = [col for col, data in sheet_data['columns'].items() 
                       if 10 < data['pct_complete'] <= 90]
        if partial_cols:
            for col in partial_cols:
                data = sheet_data['columns'][col]
                print(f"\n  {col}: {data['has_data']}/{data['has_data']+data['missing']} ({data['pct_complete']:.0f}%)")
                print(f"    Has data: {', '.join(data['countries_with_data'][:10])}")
                if len(data['countries_with_data']) > 10:
                    print(f"    ... and {len(data['countries_with_data'])-10} more")
                print(f"    Missing: {', '.join(data['countries_missing'][:10])}")
                if len(data['countries_missing']) > 10:
                    print(f"    ... and {len(data['countries_missing'])-10} more")
        else:
            print("  None")
        
        print("\n>>> SPARSE COLUMNS (1-10% filled):")
        sparse_cols = [col for col, data in sheet_data['columns'].items() 
                      if 0 < data['pct_complete'] <= 10]
        if sparse_cols:
            for col in sparse_cols:
                data = sheet_data['columns'][col]
                print(f"\n  {col}: {data['has_data']}/{data['has_data']+data['missing']} ({data['pct_complete']:.0f}%)")
                print(f"    Has data ONLY for: {', '.join(data['countries_with_data'])}")
        else:
            print("  None")
        
        print("\n>>> EMPTY COLUMNS (0% filled):")
        empty_cols = [col for col, data in sheet_data['columns'].items() 
                     if data['pct_complete'] == 0]
        if empty_cols:
            for col in empty_cols:
                print(f"  - {col}")
        else:
            print("  None")
        
        # Store sheet data
        all_data[sheet_name] = sheet_data
    
    # Create detailed summary
    print("\n" + "="*80)
    print("MASTER SUMMARY - KEY METRICS ACROSS ALL SHEETS")
    print("="*80)
    
    # Priority metrics to track
    key_metrics = {
        '5_Outcomes': {
            'indices': ['Brand Finance Soft Power Rank', 'Brand Finance Soft Power Score',
                       'Democracy Index Score', 'Democracy Index Rank', 
                       'Good Country Index Rank', 'Global Innovation Rank'],
            'economic': ['FDI Inflows (B USD)', 'Trade Balance (B USD)', 
                        'Tourism Receipts (B USD)'],
            'influence': ['Student Flows Net', 'Diplomatic Reach Score', 
                         'Media Presence Score']
        },
        '3_Infrastructure': {
            'diplomatic': ['Embassies Count', 'Consulates Count', 
                          'Diplomatic Missions Total'],
            'digital': ['Internet Penetration %', 'Mobile Penetration %', 
                       'Social Media Users M'],
            'development': ['ODA Given (M USD)', 'ODA Recipients', 
                           'Development Programs'],
            'cultural': ['Cultural Institutes Abroad', 'British Council Equivalent', 
                        'Libraries Abroad']
        },
        '4_Assets': {
            'education': ['Universities Top 500', 'International Students Hosted',
                         'Academic Publications', 'Nobel Laureates'],
            'culture': ['UNESCO Sites', 'Museums Major', 'Film Production'],
            'tourism': ['Tourist Arrivals (M)', 'Tourism Revenue (B USD)', 
                       'Hotel Rooms']
        }
    }
    
    for sheet_name, categories in key_metrics.items():
        if sheet_name in all_data:
            print(f"\n{sheet_name}:")
            print("-"*60)
            
            for category_name, metrics in categories.items():
                print(f"\n  [{category_name.upper()}]")
                
                for metric in metrics:
                    if metric in all_data[sheet_name]['columns']:
                        data = all_data[sheet_name]['columns'][metric]
                        status = "COMPLETE" if data['pct_complete'] > 90 else \
                                "PARTIAL" if data['pct_complete'] > 10 else \
                                "EMPTY" if data['pct_complete'] == 0 else "SPARSE"
                        
                        print(f"    {metric:<40} [{status:^8}] {data['has_data']:>2}/{data['has_data']+data['missing']:<2}")
                        
                        if status == "PARTIAL" and data['countries_missing']:
                            missing_str = ', '.join(data['countries_missing'][:5])
                            if len(data['countries_missing']) > 5:
                                missing_str += f" +{len(data['countries_missing'])-5} more"
                            print(f"      Missing: {missing_str}")
                        elif status == "SPARSE" and data['countries_with_data']:
                            print(f"      Only has: {', '.join(data['countries_with_data'])}")
                    else:
                        print(f"    {metric:<40} [NOT FOUND]")
    
    # Countries summary
    print("\n" + "="*80)
    print("COUNTRY COMPLETENESS SUMMARY")
    print("="*80)
    
    # Calculate completeness per country
    country_completeness = {}
    all_countries = ['Argentina', 'Australia', 'Brazil', 'Canada', 'China', 
                    'France', 'Germany', 'India', 'Indonesia', 'Italy', 
                    'Japan', 'Mexico', 'Russia', 'Saudi Arabia', 'South Africa', 
                    'South Korea', 'Turkey', 'United Kingdom', 'USA',
                    'EU', 'Kenya', 'Nigeria', 'Portugal', 'Spain', 'UAE']
    
    for country in all_countries:
        total_metrics = 0
        filled_metrics = 0
        
        for sheet_name, sheet_data in all_data.items():
            for col_name, col_data in sheet_data['columns'].items():
                if country in col_data['countries_with_data']:
                    filled_metrics += 1
                total_metrics += 1
        
        if total_metrics > 0:
            country_completeness[country] = (filled_metrics / total_metrics) * 100
        else:
            country_completeness[country] = 0
    
    # Sort by completeness
    sorted_countries = sorted(country_completeness.items(), key=lambda x: x[1], reverse=True)
    
    print("\nCountries by overall data completeness:")
    print("-"*60)
    for country, pct in sorted_countries:
        bar = '#' * int(pct/5) + '-' * (20-int(pct/5))
        print(f"{country:<20} {bar} {pct:.1f}%")
    
    # Save detailed report
    if save_report:
        report_file = f"comprehensive_status_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"Comprehensive Data Status Report\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"File: {excel_file}\n\n")
            
            # Write all column names for each sheet
            for sheet_name, sheet_data in all_data.items():
                f.write(f"\n{sheet_name}:\n")
                f.write(f"  Total columns: {sheet_data['total_cols']}\n")
                f.write(f"  Column names:\n")
                
                for col_name, col_data in sheet_data['columns'].items():
                    status = "COMPLETE" if col_data['pct_complete'] > 90 else \
                            "PARTIAL" if col_data['pct_complete'] > 10 else \
                            "EMPTY" if col_data['pct_complete'] == 0 else "SPARSE"
                    
                    f.write(f"    - {col_name} [{status}] {col_data['has_data']}/{col_data['has_data']+col_data['missing']}\n")
                    
                    if status in ["PARTIAL", "SPARSE"] and col_data['countries_missing']:
                        f.write(f"      Missing: {', '.join(col_data['countries_missing'])}\n")
            
            f.write(f"\n\nCountry Completeness:\n")
            for country, pct in sorted_countries:
                f.write(f"  {country}: {pct:.1f}%\n")
        
        print(f"\n[SAVED] Detailed report saved to: {report_file}")
    
    return all_data


def list_all_columns(excel_file='Soft_Power_Data_2025_v1.0.xlsx'):
    """Simple function to list ALL column names from ALL sheets"""
    
    print("\n" + "="*60)
    print("ALL COLUMN NAMES BY SHEET")
    print("="*60)
    
    excel = pd.ExcelFile(excel_file)
    
    all_columns_dict = {}
    
    for sheet_name in excel.sheet_names:
        df = pd.read_excel(excel, sheet_name=sheet_name)
        columns = df.columns.tolist()
        all_columns_dict[sheet_name] = columns
        
        print(f"\n{sheet_name} ({len(columns)} columns):")
        print("-"*40)
        for i, col in enumerate(columns, 1):
            print(f"  {i:3}. {col}")
    
    # Save to file
    with open('all_column_names.txt', 'w', encoding='utf-8') as f:
        f.write("All Column Names in Soft Power Data Excel\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for sheet_name, columns in all_columns_dict.items():
            f.write(f"\n{sheet_name} ({len(columns)} columns):\n")
            for i, col in enumerate(columns, 1):
                f.write(f"  {i:3}. {col}\n")
    
    print("\n[SAVED] Column list saved to: all_column_names.txt")
    
    return all_columns_dict


if __name__ == "__main__":
    print("\nCOMPREHENSIVE DATA STATUS")
    print("="*60)
    print("1. Generate comprehensive status report")
    print("2. List all column names only")
    print("3. Exit")
    
    choice = input("\nSelect option (1-3): ")
    
    if choice == "1":
        generate_comprehensive_status(save_report=True)
    elif choice == "2":
        list_all_columns()
    else:
        print("Exiting")