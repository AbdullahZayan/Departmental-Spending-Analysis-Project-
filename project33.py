import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def analyze_bw_sheet():
    print("="*70)
    print("📊 BW DEPARTMENT SPENDING ANALYSIS - 2025")
    print("="*70)
    
    # Load BW sheet data
    file_path = "MR 2025.xlsx"
    bw_data = pd.read_excel(file_path, sheet_name='BW')
    bw_data.columns = bw_data.columns.str.strip()
    
    print(f"📈 Data loaded: {bw_data.shape[0]} rows, {bw_data.shape[1]} columns")
    
    # Select and clean data
    bw_clean = bw_data[['Department', 'Amount', 'Currency']].copy()
    bw_clean = bw_clean.dropna(subset=['Amount', 'Department', 'Currency'])
    
    # Remove canceled/on hold entries
    bw_clean = bw_clean[~bw_clean['Amount'].astype(str).str.lower().isin(['canceled', 'on hold'])]
    
    # Convert to numeric
    bw_clean['Amount'] = pd.to_numeric(bw_clean['Amount'], errors='coerce')
    bw_clean = bw_clean.dropna(subset=['Amount'])
    
    print(f"💰 Currencies: {bw_clean['Currency'].unique()}")
    print(f"🏢 Departments: {bw_clean['Department'].unique()}")
    print(f"✅ Clean data: {bw_clean.shape[0]} transactions")
    
    # Exchange rates (approximate) - All three currencies for BW sheet
    exchange_rates_to_kwd = {
        'KWD': 1.0, 
        'USD': 0.31,
        'AED': 0.085
    }
    
    # Convert to KWD
    bw_clean['Converted Amount (KWD)'] = bw_clean.apply(
        lambda row: row['Amount'] * exchange_rates_to_kwd.get(row['Currency'], 1.0), 
        axis=1
    )
    
    # Calculate spending by department
    spending_by_dept = bw_clean.groupby('Department', as_index=False)['Converted Amount (KWD)'].sum()
    spending_by_dept_sorted = spending_by_dept.sort_values('Converted Amount (KWD)', ascending=False)
    
    # Display results
    print("\n" + "="*70)
    print("🎯 DEPARTMENT SPENDING RANKING (BW)")
    print("="*70)
    for i, (_, row) in enumerate(spending_by_dept_sorted.iterrows(), 1):
        print(f"{i:2d}. {row['Department']:25} {row['Converted Amount (KWD)']:12,.2f} KWD")
    
    total_spending = spending_by_dept_sorted['Converted Amount (KWD)'].sum()
    print("="*70)
    print(f"📈 TOTAL SPENDING: {total_spending:,.2f} KWD")
    
    # Calculate insights
    top_2_spending = spending_by_dept_sorted.head(2)['Converted Amount (KWD)'].sum()
    top_2_percentage = (top_2_spending / total_spending) * 100
    top_dept_percentage = (spending_by_dept_sorted.iloc[0]['Converted Amount (KWD)'] / total_spending) * 100
    
    if len(spending_by_dept_sorted) > 1:
        second_dept_percentage = (spending_by_dept_sorted.iloc[1]['Converted Amount (KWD)'] / total_spending) * 100
    else:
        second_dept_percentage = 0
    
    insights_data = {
        'total_spending': total_spending,
        'top_2_percentage': top_2_percentage,
        'top_dept_percentage': top_dept_percentage,
        'second_dept_percentage': second_dept_percentage,
        'top_dept_name': spending_by_dept_sorted.iloc[0]['Department'],
        'second_dept_name': spending_by_dept_sorted.iloc[1]['Department'] if len(spending_by_dept_sorted) > 1 else '',
        'num_currencies': len(bw_clean['Currency'].unique()),
        'num_departments': len(spending_by_dept_sorted)
    }
    
    # Create visualization
    create_bw_dashboard(bw_clean, spending_by_dept_sorted, insights_data)
    
    # KEY INSIGHTS SECTION
    print("\n" + "="*70)
    print("🔍 KEY INSIGHTS DASHBOARD")
    print("="*70)
    
    print("\n✅ POSITIVE SIGNALS:")
    print("-" * 50)
    print(f"• {insights_data['top_dept_name']} dominates spending: {top_dept_percentage:.1f}% of total")
    print("• Clear departmental focus")
    print(f"• {insights_data['num_currencies']} currencies used shows international operations")
    
    print("\n⚠️ AREAS TO WATCH:")
    print("-" * 50)
    print(f"• Heavy concentration in {insights_data['top_dept_name']}")
    print(f"• {top_2_percentage:.1f}% of spending by top 2 departments")
    
    print("\n📊 QUICK STATISTICS:")
    print("-" * 50)
    print(f"• Total Spending: {total_spending:,.0f} KWD")
    print(f"• Average per Dept: {total_spending/len(spending_by_dept_sorted):,.0f} KWD")
    print(f"• Departments: {len(spending_by_dept_sorted)}")
    print(f"• Currencies Used: {len(bw_clean['Currency'].unique())} (KWD, USD, AED)")

def create_bw_dashboard(bw_clean, spending_by_dept_sorted, insights_data):
    plt.style.use('seaborn-v0_8')
    
    # Create a 3x2 grid
    fig = plt.figure(figsize=(20, 15))
    gs = plt.GridSpec(3, 2, figure=fig, height_ratios=[1, 1, 0.8])
    
    # Create subplots
    ax1 = fig.add_subplot(gs[0, 0])  # Main bar chart
    ax2 = fig.add_subplot(gs[0, 1])  # Pie chart
    ax3 = fig.add_subplot(gs[1, 0])  # Currency breakdown
    ax4 = fig.add_subplot(gs[1, 1])  # Horizontal ranking
    ax5 = fig.add_subplot(gs[2, :])  # Key insights
    
    # Main title
    fig.suptitle('💰 BW DEPARTMENT SPENDING ANALYSIS - 2025', 
                 fontsize=18, fontweight='bold', color='#A23B72')
    
    colors = ['#A23B72', '#2E86AB', '#F18F01', '#C73E1D', '#6A8EAE']
    
    # 1. Main Bar Chart
    bars = ax1.bar(spending_by_dept_sorted['Department'], 
                   spending_by_dept_sorted['Converted Amount (KWD)'],
                   color=colors[:len(spending_by_dept_sorted)], alpha=0.8)
    
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 100,
                 f'{height:,.0f}', ha='center', va='bottom', fontweight='bold', fontsize=9)
    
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
    
    # 3. Currency Breakdown - KWD, USD, AED for BW
    currency_data = bw_clean.groupby('Currency')['Converted Amount (KWD)'].sum()
    currency_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']  # Three colors for KWD, USD, AED
    bars3 = ax3.bar(currency_data.index, currency_data.values, 
                    color=currency_colors[:len(currency_data)])
    
    for bar in bars3:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + 50,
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
        ax4.text(amount + 100, bar.get_y() + bar.get_height()/2,
                 f'{amount:,.0f}', va='center', fontweight='bold', fontsize=8)
    
    # 5. KEY INSIGHTS SECTION
    ax5.axis('off')
    ax5.set_title('🔍 KEY INSIGHTS DASHBOARD', fontsize=16, fontweight='bold', color='#A23B72', pad=20)
    
    # Prepare insights text
    insights_text = [
        "✅ POSITIVE SIGNALS:",
        f"• {insights_data['top_dept_name']} dominates spending: {insights_data['top_dept_percentage']:.1f}% of total",
        "• Clear departmental focus and specialization",
        f"• {insights_data['num_currencies']} currencies used shows international operations",
        "",
        "⚠️ AREAS TO WATCH:",
        f"• Heavy concentration in {insights_data['top_dept_name']}",
        f"• {insights_data['top_2_percentage']:.1f}% of spending by top 2 departments",
        "• Consider diversifying departmental investments",
        "",
        "📊 QUICK STATISTICS:",
        f"• Total Spending: {insights_data['total_spending']:,.0f} KWD",
        f"• Average per Dept: {insights_data['total_spending']/insights_data['num_departments']:,.0f} KWD",
        f"• Departments: {insights_data['num_departments']}",
        f"• Currencies Used: {insights_data['num_currencies']} (KWD, USD, AED)"
    ]
    
    # Display insights text
    ax5.text(0.02, 0.95, '\n'.join(insights_text), transform=ax5.transAxes,
             fontsize=11, verticalalignment='top', linespacing=1.5,
             bbox=dict(boxstyle="round,pad=1", facecolor='lightpink', alpha=0.3))
    
    plt.tight_layout()
    plt.savefig('bw_analysis_2025.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\n✅ BW Dashboard saved as 'bw_analysis_2025.png'")

if __name__ == "__main__":
    analyze_bw_sheet()