import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def analyze_bo_rf():
    print("="*70)
    print("📊 BO RF DEPARTMENT SPENDING ANALYSIS - 2024")
    print("="*70)
    
    # Load BO RF sheet
    file_path = "MR 2024.xlsx"
    bo_data = pd.read_excel(file_path, sheet_name='BO RF')
    bo_data.columns = bo_data.columns.str.strip()
    
    print(f"📈 Data loaded: {bo_data.shape[0]} rows, {bo_data.shape[1]} columns")
    
    # Select and clean data
    bo_clean = bo_data[['Department', 'Amount', 'Currency']].copy()
    bo_clean = bo_clean.dropna(subset=['Amount', 'Department', 'Currency'])
    
    # Remove canceled/on hold entries and convert to numeric
    bo_clean = bo_clean[~bo_clean['Amount'].astype(str).str.lower().isin(['canceled', 'on hold', 'cnaceled'])]
    bo_clean['Amount'] = pd.to_numeric(bo_clean['Amount'], errors='coerce')
    bo_clean = bo_clean.dropna(subset=['Amount'])
    
    print(f"💰 Currencies: {bo_clean['Currency'].unique()}")
    print(f"🏢 Departments: {bo_clean['Department'].unique()}")
    print(f"✅ Clean data: {bo_clean.shape[0]} transactions")
    
    # Exchange rates
    exchange_rates_to_kwd = {
        'KWD': 1.0, 'USD': 0.31, 'EUR': 0.34, 'AED': 0.085
    }
    
    # Convert to KWD - FIXED THE SYNTAX ERROR HERE
    bo_clean['Converted Amount (KWD)'] = bo_clean.apply(
        lambda row: row['Amount'] * exchange_rates_to_kwd.get(row['Currency'], 1.0), 
        axis=1
    )
    
    # Calculate spending by department
    spending_by_dept = bo_clean.groupby('Department', as_index=False)['Converted Amount (KWD)'].sum()
    spending_by_dept_sorted = spending_by_dept.sort_values('Converted Amount (KWD)', ascending=False)
    
    # Display results
    print("\n" + "="*70)
    print("🎯 DEPARTMENT SPENDING RANKING (BO RF)")
    print("="*70)
    for i, (_, row) in enumerate(spending_by_dept_sorted.iterrows(), 1):
        print(f"{i:2d}. {row['Department']:25} {row['Converted Amount (KWD)']:12,.2f} KWD")
    
    total_spending = spending_by_dept_sorted['Converted Amount (KWD)'].sum()
    print("="*70)
    print(f"📈 TOTAL SPENDING: {total_spending:,.2f} KWD")
    
    # Calculate insights for dashboard
    top_2_spending = spending_by_dept_sorted.head(2)['Converted Amount (KWD)'].sum()
    top_2_percentage = (top_2_spending / total_spending) * 100
    top_dept_percentage = (spending_by_dept_sorted.iloc[0]['Converted Amount (KWD)'] / total_spending) * 100
    second_dept_percentage = (spending_by_dept_sorted.iloc[1]['Converted Amount (KWD)'] / total_spending) * 100
    
    # Calculate gap between departments
    if len(spending_by_dept_sorted) >= 3:
        gap_second_third = abs(spending_by_dept_sorted.iloc[1]['Converted Amount (KWD)'] - spending_by_dept_sorted.iloc[2]['Converted Amount (KWD)'])
    else:
        gap_second_third = 0
    
    insights_data = {
        'total_spending': total_spending,
        'top_2_percentage': top_2_percentage,
        'top_dept_percentage': top_dept_percentage,
        'second_dept_percentage': second_dept_percentage,
        'top_dept_name': spending_by_dept_sorted.iloc[0]['Department'],
        'second_dept_name': spending_by_dept_sorted.iloc[1]['Department'],
        'third_dept_name': spending_by_dept_sorted.iloc[2]['Department'] if len(spending_by_dept_sorted) >= 3 else '',
        'gap_second_third': gap_second_third,
        'num_currencies': len(bo_clean['Currency'].unique()),
        'num_departments': len(spending_by_dept_sorted)
    }
    
    # Create visualization with insights
    create_bo_dashboard(bo_clean, spending_by_dept_sorted, insights_data)
    
    # KEY INSIGHTS SECTION - Console output
    print("\n" + "="*70)
    print("🔍 KEY INSIGHTS DASHBOARD")
    print("="*70)
    
    print("\n✅ POSITIVE SIGNALS:")
    print("-" * 50)
    print(f"• {insights_data['top_dept_name']} leads spending: {top_dept_percentage:.1f}% of total")
    print("• Clear spending hierarchy established")
    print(f"• Multiple currency usage ({len(bo_clean['Currency'].unique())}) shows flexibility")
    
    print("\n⚠️ AREAS TO WATCH:")
    print("-" * 50)
    print(f"• Large gap between top 3 and other departments")
    if len(spending_by_dept_sorted) >= 3:
        print(f"• {insights_data['third_dept_name']} very close to {insights_data['second_dept_name']} (gap: {gap_second_third:,.0f} KWD)")
    print(f"• {top_2_percentage:.1f}% of spending by top 2 departments")
    
    print("\n📊 QUICK STATISTICS:")
    print("-" * 50)
    print(f"• Total Spending: {total_spending:,.0f} KWD")
    print(f"• Average per Dept: {total_spending/len(spending_by_dept_sorted):,.0f} KWD")
    print(f"• Departments: {len(spending_by_dept_sorted)}")
    print(f"• Currencies Used: {len(bo_clean['Currency'].unique())}")

def create_bo_dashboard(bo_clean, spending_by_dept_sorted, insights_data):
    plt.style.use('seaborn-v0_8')
    
    # Create a 3x2 grid instead of 2x2 to accommodate insights
    fig = plt.figure(figsize=(20, 15))
    
    # Define the grid layout
    gs = plt.GridSpec(3, 2, figure=fig, height_ratios=[1, 1, 0.8])
    
    # Create subplots
    ax1 = fig.add_subplot(gs[0, 0])  # Main bar chart
    ax2 = fig.add_subplot(gs[0, 1])  # Pie chart
    ax3 = fig.add_subplot(gs[1, 0])  # Currency breakdown
    ax4 = fig.add_subplot(gs[1, 1])  # Horizontal ranking
    ax5 = fig.add_subplot(gs[2, :])  # Key insights (full width at bottom)
    
    # Main title
    fig.suptitle('💰 BO RF DEPARTMENT SPENDING ANALYSIS - 2024', 
                 fontsize=18, fontweight='bold', color='#2E86AB')
    
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A8EAE', '#8A9A5B']
    
    # 1. Main Bar Chart
    bars = ax1.bar(spending_by_dept_sorted['Department'], 
                   spending_by_dept_sorted['Converted Amount (KWD)'],
                   color=colors[:len(spending_by_dept_sorted)], alpha=0.8)
    
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 1000,
                 f'{height:,.0f}', ha='center', va='bottom', fontweight='bold', fontsize=8)
    
    ax1.set_title('📊 TOTAL SPENDING BY DEPARTMENT', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Amount (KWD)', fontsize=12)
    ax1.tick_params(axis='x', rotation=45)
    ax1.grid(axis='y', alpha=0.3)
    
    # 2. Pie Chart
    wedges, texts, autotexts = ax2.pie(spending_by_dept_sorted['Converted Amount (KWD)'],
                                       labels=spending_by_dept_sorted['Department'],
                                       autopct='%1.1f%%', colors=colors[:len(spending_by_dept_sorted)],
                                       startangle=90)
    ax2.set_title('🥧 SPENDING DISTRIBUTION', fontsize=14, fontweight='bold')
    
    # 3. Currency Breakdown
    currency_data = bo_clean.groupby('Currency')['Converted Amount (KWD)'].sum()
    currency_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    bars3 = ax3.bar(currency_data.index, currency_data.values, 
                    color=currency_colors[:len(currency_data)])
    
    for bar in bars3:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + 500,
                 f'{height:,.0f}', ha='center', va='bottom', fontsize=9)
    
    ax3.set_title('💱 SPENDING BY CURRENCY', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Amount (KWD)')
    
    # 4. Horizontal Ranking
    y_pos = np.arange(len(spending_by_dept_sorted))
    bars4 = ax4.barh(y_pos, spending_by_dept_sorted['Converted Amount (KWD)'],
                     color=colors[:len(spending_by_dept_sorted)], alpha=0.7)
    
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels(spending_by_dept_sorted['Department'])
    ax4.invert_yaxis()
    ax4.set_xlabel('Amount (KWD)')
    ax4.set_title('🏆 SPENDING RANKING', fontsize=14, fontweight='bold')
    ax4.grid(axis='x', alpha=0.3)
    
    for i, (bar, amount) in enumerate(zip(bars4, spending_by_dept_sorted['Converted Amount (KWD)'])):
        ax4.text(amount + 1000, bar.get_y() + bar.get_height()/2,
                 f'{amount:,.0f}', va='center', fontweight='bold', fontsize=8)
    
    # 5. KEY INSIGHTS SECTION - CORRECTED BASED ON ACTUAL DATA
    ax5.axis('off')  # Turn off axis for text display
    ax5.set_title('🔍 KEY INSIGHTS DASHBOARD', fontsize=16, fontweight='bold', color='#2E86AB', pad=20)
    
    # Prepare insights text - DYNAMICALLY USING ACTUAL DEPARTMENT NAMES
    insights_text = [
        "✅ POSITIVE SIGNALS:",
        f"• {insights_data['top_dept_name']} leads spending: {insights_data['top_dept_percentage']:.1f}% of total",
        "• Clear spending hierarchy established",
        f"• Multiple currency usage ({insights_data['num_currencies']}) shows flexibility",
        "",
        "⚠️ AREAS TO WATCH:",
        "• Large gap between top 3 and other departments",
        f"• {insights_data['third_dept_name']} very close to {insights_data['second_dept_name']} (gap: {insights_data['gap_second_third']:,.0f} KWD)" if insights_data['gap_second_third'] > 0 else "• Significant spending concentration in top departments",
        f"• {insights_data['top_2_percentage']:.1f}% of spending by top 2 departments",
        "",
        "📊 QUICK STATISTICS:",
        f"• Total Spending: {insights_data['total_spending']:,.0f} KWD",
        f"• Average per Dept: {insights_data['total_spending']/insights_data['num_departments']:,.0f} KWD",
        f"• Departments: {insights_data['num_departments']}",
        f"• Currencies Used: {insights_data['num_currencies']}"
    ]
    
    # Display insights text
    ax5.text(0.02, 0.95, '\n'.join(insights_text), transform=ax5.transAxes,
             fontsize=11, verticalalignment='top', linespacing=1.5,
             bbox=dict(boxstyle="round,pad=1", facecolor='lightblue', alpha=0.3))
    
    plt.tight_layout()
    plt.savefig('bo_rf_analysis_2024.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\n✅ BO RF Dashboard saved as 'bo_rf_analysis_2024.png'")

if __name__ == "__main__":
    analyze_bo_rf()