import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def analyze_and_export_all_sheets():
    """
    Complete analysis of both BO and BW sheets with Power BI export
    """
    print("="*80)
    print("🎯 COMPLETE 2025 SPENDING ANALYSIS + POWER BI EXPORT")
    print("="*80)
    
    file_path = "MR 2025.xlsx"
    
    # Analyze both sheets
    bo_clean, bo_insights = analyze_bo_sheet(file_path)
    bw_clean, bw_insights = analyze_bw_sheet(file_path)
    
    # Export cleaned data for Power BI
    export_for_power_bi(bo_clean, bw_clean)
    
    # Create combined insights
    print_combined_insights(bo_insights, bw_insights)

def analyze_bo_sheet(file_path):
    """Analyze BO sheet and return cleaned data"""
    print("\n📊 ANALYZING BO SHEET...")
    
    bo_data = pd.read_excel(file_path, sheet_name='BO')
    bo_data.columns = bo_data.columns.str.strip()
    
    # Select and clean data
    bo_clean = bo_data[['Department', 'Amount', 'Currency']].copy()
    bo_clean = bo_clean.dropna(subset=['Amount', 'Department', 'Currency'])
    
    # Handle problematic cells
    bo_clean['Amount'] = bo_clean['Amount'].astype(str)
    bo_clean = bo_clean[~bo_clean['Amount'].str.contains('or', na=False)]
    bo_clean['Amount'] = pd.to_numeric(bo_clean['Amount'], errors='coerce')
    bo_clean = bo_clean.dropna(subset=['Amount'])
    
    # Currency conversion
    exchange_rates = {'KWD': 1.0, 'USD': 0.31, 'AED': 0.085}
    bo_clean['Amount_KWD'] = bo_clean.apply(
        lambda row: row['Amount'] * exchange_rates.get(row['Currency'], 1.0), 
        axis=1
    )
    
    # Calculate insights
    spending_by_dept = bo_clean.groupby('Department', as_index=False)['Amount_KWD'].sum()
    spending_by_dept_sorted = spending_by_dept.sort_values('Amount_KWD', ascending=False)
    
    total_spending = spending_by_dept_sorted['Amount_KWD'].sum()
    top_dept_percentage = (spending_by_dept_sorted.iloc[0]['Amount_KWD'] / total_spending) * 100
    
    insights = {
        'sheet_name': 'BO',
        'total_spending': total_spending,
        'top_dept': spending_by_dept_sorted.iloc[0]['Department'],
        'top_dept_percentage': top_dept_percentage,
        'num_departments': len(spending_by_dept_sorted),
        'num_transactions': len(bo_clean),
        'currencies_used': list(bo_clean['Currency'].unique())
    }
    
    # Display results
    print(f"✅ BO Cleaned: {len(bo_clean)} transactions")
    print(f"💰 Total BO Spending: {total_spending:,.2f} KWD")
    print(f"🏆 Top BO Department: {insights['top_dept']} ({top_dept_percentage:.1f}%)")
    
    return bo_clean, insights

def analyze_bw_sheet(file_path):
    """Analyze BW sheet and return cleaned data"""
    print("\n📊 ANALYZING BW SHEET...")
    
    bw_data = pd.read_excel(file_path, sheet_name='BW')
    bw_data.columns = bw_data.columns.str.strip()
    
    # Select and clean data
    bw_clean = bw_data[['Department', 'Amount', 'Currency']].copy()
    bw_clean = bw_clean.dropna(subset=['Amount', 'Department', 'Currency'])
    
    # Remove canceled/on hold entries
    bw_clean = bw_clean[~bw_clean['Amount'].astype(str).str.lower().isin(['canceled', 'on hold'])]
    bw_clean['Amount'] = pd.to_numeric(bw_clean['Amount'], errors='coerce')
    bw_clean = bw_clean.dropna(subset=['Amount'])
    
    # Currency conversion
    exchange_rates = {'KWD': 1.0, 'USD': 0.31, 'AED': 0.085}
    bw_clean['Amount_KWD'] = bw_clean.apply(
        lambda row: row['Amount'] * exchange_rates.get(row['Currency'], 1.0), 
        axis=1
    )
    
    # Calculate insights
    spending_by_dept = bw_clean.groupby('Department', as_index=False)['Amount_KWD'].sum()
    spending_by_dept_sorted = spending_by_dept.sort_values('Amount_KWD', ascending=False)
    
    total_spending = spending_by_dept_sorted['Amount_KWD'].sum()
    top_dept_percentage = (spending_by_dept_sorted.iloc[0]['Amount_KWD'] / total_spending) * 100
    
    insights = {
        'sheet_name': 'BW',
        'total_spending': total_spending,
        'top_dept': spending_by_dept_sorted.iloc[0]['Department'],
        'top_dept_percentage': top_dept_percentage,
        'num_departments': len(spending_by_dept_sorted),
        'num_transactions': len(bw_clean),
        'currencies_used': list(bw_clean['Currency'].unique())
    }
    
    # Display results
    print(f"✅ BW Cleaned: {len(bw_clean)} transactions")
    print(f"💰 Total BW Spending: {total_spending:,.2f} KWD")
    print(f"🏆 Top BW Department: {insights['top_dept']} ({top_dept_percentage:.1f}%)")
    
    return bw_clean, insights

def export_for_power_bi(bo_clean, bw_clean):
    """
    Export cleaned data in multiple formats for Power BI
    """
    print("\n" + "="*80)
    print("📤 EXPORTING DATA FOR POWER BI")
    print("="*80)
    
    # Add source identifiers
    bo_clean['Data_Source'] = 'BO'
    bw_clean['Data_Source'] = 'BW'
    
    # Combine both datasets
    combined_data = pd.concat([bo_clean, bw_clean], ignore_index=True)
    
    # Add additional columns for Power BI
    combined_data['Year'] = 2025
    combined_data['Month'] = 'All'  # You can add actual months if available
    combined_data['Status'] = 'Processed'
    combined_data['Transaction_ID'] = range(1, len(combined_data) + 1)
    
    # Create optimized Power BI dataset
    powerbi_data = combined_data[[
        'Transaction_ID', 'Data_Source', 'Department', 'Amount', 'Currency', 
        'Amount_KWD', 'Year', 'Month', 'Status'
    ]]
    
    # Export in multiple formats
    print("💾 Saving files...")
    
    # 1. Excel format (main export)
    powerbi_data.to_excel('POWER_BI_READY_2025.xlsx', index=False)
    print("✅ Excel file saved: 'POWER_BI_READY_2025.xlsx'")
    
    # 2. CSV format (Power BI favorite)
    powerbi_data.to_csv('POWER_BI_READY_2025.csv', index=False)
    print("✅ CSV file saved: 'POWER_BI_READY_2025.csv'")
    
    # 3. Separate sheets in one file
    with pd.ExcelWriter('ANALYSIS_READY_2025.xlsx') as writer:
        bo_clean.to_excel(writer, sheet_name='BO_Cleaned', index=False)
        bw_clean.to_excel(writer, sheet_name='BW_Cleaned', index=False)
        combined_data.to_excel(writer, sheet_name='Combined_Data', index=False)
    
    print("✅ Multi-sheet file saved: 'ANALYSIS_READY_2025.xlsx'")
    
    # 4. Summary statistics
    summary_stats = {
        'Metric': ['Total Transactions', 'Total Spending (KWD)', 'BO Transactions', 
                  'BW Transactions', 'Departments Count', 'Currencies Used'],
        'Value': [
            len(combined_data),
            combined_data['Amount_KWD'].sum(),
            len(bo_clean),
            len(bw_clean),
            combined_data['Department'].nunique(),
            combined_data['Currency'].nunique()
        ]
    }
    
    summary_df = pd.DataFrame(summary_stats)
    summary_df.to_csv('SUMMARY_STATISTICS_2025.csv', index=False)
    print("✅ Summary statistics saved: 'SUMMARY_STATISTICS_2025.csv'")
    
    print(f"\n🎯 POWER BI READY FILES CREATED:")
    print(f"   • POWER_BI_READY_2025.xlsx - Main file for import")
    print(f"   • POWER_BI_READY_2025.csv  - Alternative format")
    print(f"   • ANALYSIS_READY_2025.xlsx - Separate sheets")
    print(f"   • SUMMARY_STATISTICS_2025.csv - Quick overview")

def print_combined_insights(bo_insights, bw_insights):
    """
    Print combined insights from both sheets
    """
    print("\n" + "="*80)
    print("🔍 COMBINED BUSINESS INSIGHTS")
    print("="*80)
    
    total_combined = bo_insights['total_spending'] + bw_insights['total_spending']
    bo_percentage = (bo_insights['total_spending'] / total_combined) * 100
    bw_percentage = (bw_insights['total_spending'] / total_combined) * 100
    
    print(f"\n📈 OVERALL SPENDING BREAKDOWN:")
    print(f"   • BO: {bo_insights['total_spending']:,.2f} KWD ({bo_percentage:.1f}%)")
    print(f"   • BW: {bw_insights['total_spending']:,.2f} KWD ({bw_percentage:.1f}%)")
    print(f"   • TOTAL: {total_combined:,.2f} KWD")
    
    print(f"\n🏆 TOP SPENDING DEPARTMENTS:")
    print(f"   • BO: {bo_insights['top_dept']} ({bo_insights['top_dept_percentage']:.1f}% of BO)")
    print(f"   • BW: {bw_insights['top_dept']} ({bw_insights['top_dept_percentage']:.1f}% of BW)")
    
    print(f"\n📊 TRANSACTION VOLUME:")
    print(f"   • BO: {bo_insights['num_transactions']} transactions")
    print(f"   • BW: {bw_insights['num_transactions']} transactions")
    print(f"   • TOTAL: {bo_insights['num_transactions'] + bw_insights['num_transactions']} transactions")
    
    print(f"\n💱 CURRENCIES USED:")
    all_currencies = set(bo_insights['currencies_used'] + bw_insights['currencies_used'])
    print(f"   • {', '.join(all_currencies)}")

def create_quick_dashboard(bo_clean, bw_clean):
    """
    Create a simple combined dashboard
    """
    # Combine data for visualization
    bo_clean['Source'] = 'BO'
    bw_clean['Source'] = 'BW'
    combined = pd.concat([bo_clean, bw_clean])
    
    # Create simple comparison chart
    plt.figure(figsize=(12, 8))
    
    # Spending by source
    source_spending = combined.groupby('Source')['Amount_KWD'].sum()
    
    plt.subplot(2, 2, 1)
    plt.bar(source_spending.index, source_spending.values, color=['#2E86AB', '#A23B72'])
    plt.title('Total Spending by Business Unit')
    plt.ylabel('Amount (KWD)')
    
    for i, v in enumerate(source_spending.values):
        plt.text(i, v + 1000, f'{v:,.0f}', ha='center', va='bottom', fontweight='bold')
    
    # Department distribution
    plt.subplot(2, 2, 2)
    dept_spending = combined.groupby('Department')['Amount_KWD'].sum().sort_values(ascending=False)
    plt.bar(range(len(dept_spending)), dept_spending.values, color='skyblue')
    plt.title('Spending by Department (Combined)')
    plt.xticks(range(len(dept_spending)), dept_spending.index, rotation=45)
    plt.ylabel('Amount (KWD)')
    
    # Currency breakdown
    plt.subplot(2, 2, 3)
    currency_spending = combined.groupby('Currency')['Amount_KWD'].sum()
    plt.pie(currency_spending.values, labels=currency_spending.index, autopct='%1.1f%%')
    plt.title('Currency Distribution')
    
    # Transaction count
    plt.subplot(2, 2, 4)
    transaction_count = combined.groupby('Source').size()
    plt.bar(transaction_count.index, transaction_count.values, color=['lightgreen', 'lightcoral'])
    plt.title('Transaction Count by Business Unit')
    plt.ylabel('Number of Transactions')
    
    for i, v in enumerate(transaction_count.values):
        plt.text(i, v + 1, str(v), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('COMBINED_OVERVIEW_2025.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\n✅ Combined overview saved: 'COMBINED_OVERVIEW_2025.png'")

if __name__ == "__main__":
    # Run complete analysis
    bo_clean, bo_insights = analyze_bo_sheet("MR 2025.xlsx")
    bw_clean, bw_insights = analyze_bw_sheet("MR 2025.xlsx")
    
    # Export for Power BI
    export_for_power_bi(bo_clean, bw_clean)
    
    # Create quick dashboard
    create_quick_dashboard(bo_clean, bw_clean)
    
    # Print final summary
    print("\n" + "="*80)
    print("🎉 ANALYSIS COMPLETE! READY FOR POWER BI IMPORT")
    print("="*80)
    print("\n📁 FILES CREATED:")
    print("   1. POWER_BI_READY_2025.xlsx - Main import file")
    print("   2. POWER_BI_READY_2025.csv  - Alternative format") 
    print("   3. ANALYSIS_READY_2025.xlsx - Separate sheets")
    print("   4. SUMMARY_STATISTICS_2025.csv - Quick stats")
    print("   5. COMBINED_OVERVIEW_2025.png - Visual summary")
    print("\n🚀 NEXT STEP: Import 'POWER_BI_READY_2025.xlsx' into Power BI")