import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def compare_2024_departments():
    print("="*70)
    print("🏆 DEPARTMENT SPENDING COMPARISON - 2024")
    print("="*70)
    
    # Load both sheets
    file_path = "MR 2024.xlsx"
    
    # BO RF Sheet
    bo_data = pd.read_excel(file_path, sheet_name='BO RF')
    bo_data.columns = bo_data.columns.str.strip()
    bo_clean = bo_data[['Department', 'Amount', 'Currency']].copy()
    bo_clean = bo_clean.dropna(subset=['Amount', 'Department', 'Currency'])
    
    # Remove canceled/on hold entries and convert to numeric
    bo_clean = bo_clean[~bo_clean['Amount'].astype(str).str.lower().isin(['canceled', 'on hold', 'cnaceled'])]
    bo_clean['Amount'] = pd.to_numeric(bo_clean['Amount'], errors='coerce')
    bo_clean = bo_clean.dropna(subset=['Amount'])
    
    # BW RF Sheet
    bw_data = pd.read_excel(file_path, sheet_name='BW RF')
    bw_data.columns = bw_data.columns.str.strip()
    bw_clean = bw_data[['Department', 'Amount', 'Currency']].copy()
    bw_clean = bw_clean.dropna(subset=['Amount', 'Department', 'Currency'])
    
    # Remove canceled/on hold entries and convert to numeric
    bw_clean = bw_clean[~bw_clean['Amount'].astype(str).str.lower().isin(['canceled', 'on hold', 'cnaceled'])]
    bw_clean['Amount'] = pd.to_numeric(bw_clean['Amount'], errors='coerce')
    bw_clean = bw_clean.dropna(subset=['Amount'])
    
    print(f"📊 BO RF Data: {bo_clean.shape[0]} transactions")
    print(f"📊 BW RF Data: {bw_clean.shape[0]} transactions")
    
    # Exchange rates
    exchange_rates_to_kwd = {
        'KWD': 1.0, 'USD': 0.31, 'EUR': 0.34, 'AED': 0.085
    }
    
    # Convert both to KWD
    bo_clean['Converted Amount (KWD)'] = bo_clean.apply(
        lambda row: row['Amount'] * exchange_rates_to_kwd.get(row['Currency'], 1.0), axis=1)
    bo_clean['Sheet'] = 'BO RF'
    
    bw_clean['Converted Amount (KWD)'] = bw_clean.apply(
        lambda row: row['Amount'] * exchange_rates_to_kwd.get(row['Currency'], 1.0), axis=1)
    bw_clean['Sheet'] = 'BW RF'
    
    # Combine both sheets
    all_data = pd.concat([bo_clean, bw_clean])
    
    # Calculate total spending by department across both sheets
    total_by_dept = all_data.groupby('Department', as_index=False)['Converted Amount (KWD)'].sum()
    total_by_dept_sorted = total_by_dept.sort_values('Converted Amount (KWD)', ascending=False)
    
    # Calculate spending by department and sheet
    dept_sheet_spending = all_data.groupby(['Department', 'Sheet'])['Converted Amount (KWD)'].sum().unstack(fill_value=0)
    
    # Display results
    print("\n🏆 OVERALL DEPARTMENT SPENDING RANKING 2024:")
    print("="*70)
    for i, (_, row) in enumerate(total_by_dept_sorted.iterrows(), 1):
        print(f"{i:2d}. {row['Department']:25} {row['Converted Amount (KWD)']:12,.2f} KWD")
    
    total_spending = total_by_dept_sorted['Converted Amount (KWD)'].sum()
    print("="*70)
    print(f"📈 GRAND TOTAL SPENDING: {total_spending:,.2f} KWD")
    
    # Which department spends the most?
    top_department = total_by_dept_sorted.iloc[0]
    print(f"\n🎯 HIGHEST SPENDING DEPARTMENT: {top_department['Department']}")
    print(f"💵 Amount: {top_department['Converted Amount (KWD)']:,.2f} KWD")
    print(f"📊 Percentage of Total: {(top_department['Converted Amount (KWD)']/total_spending)*100:.1f}%")
    
    # Compare BO RF vs BW RF total spending
    bo_total = bo_clean['Converted Amount (KWD)'].sum()
    bw_total = bw_clean['Converted Amount (KWD)'].sum()
    
    print(f"\n📋 SHEET COMPARISON:")
    print(f"• BO RF Sheet Total: {bo_total:,.2f} KWD")
    print(f"• BW RF Sheet Total: {bw_total:,.2f} KWD")
    print(f"• BO RF is {bo_total/bw_total:.1f}x larger than BW RF")
    
    # Create comprehensive dashboard
    create_2024_comparison_dashboard(all_data, total_by_dept_sorted, dept_sheet_spending, bo_total, bw_total, total_spending)

def create_2024_comparison_dashboard(all_data, total_by_dept_sorted, dept_sheet_spending, bo_total, bw_total, total_spending):
    plt.style.use('seaborn-v0_8')
    
    # Create figure with subplots
    fig = plt.figure(figsize=(20, 16))
    
    # Define the grid layout
    gs = plt.GridSpec(3, 3, figure=fig, height_ratios=[1, 1, 0.8])
    
    # Create subplots
    ax1 = fig.add_subplot(gs[0, :2])  # Main department ranking
    ax2 = fig.add_subplot(gs[0, 2])   # BO RF vs BW RF pie chart
    ax3 = fig.add_subplot(gs[1, 0])   # Currency distribution
    ax4 = fig.add_subplot(gs[1, 1])   # Department by sheet
    ax5 = fig.add_subplot(gs[1, 2])   # Top departments breakdown
    ax6 = fig.add_subplot(gs[2, :])   # Key insights
    
    # Main title
    fig.suptitle('🏆 DEPARTMENT SPENDING COMPARISON 2024 - BO RF vs BW RF', 
                 fontsize=18, fontweight='bold', color='#2E86AB')
    
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A8EAE', '#8A9A5B', '#00A8E8', '#007EA7']
    
    # 1. Main Department Ranking (Horizontal Bar Chart)
    y_pos = np.arange(len(total_by_dept_sorted))
    bars = ax1.barh(y_pos, total_by_dept_sorted['Converted Amount (KWD)'],
                   color=colors[:len(total_by_dept_sorted)], alpha=0.8)
    
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(total_by_dept_sorted['Department'])
    ax1.invert_yaxis()
    ax1.set_xlabel('Amount (KWD)', fontsize=12)
    ax1.set_title('📊 OVERALL DEPARTMENT SPENDING RANKING', fontsize=14, fontweight='bold')
    ax1.grid(axis='x', alpha=0.3)
    
    # Add value labels on bars
    for i, (bar, amount) in enumerate(zip(bars, total_by_dept_sorted['Converted Amount (KWD)'])):
        ax1.text(amount + total_spending*0.01, bar.get_y() + bar.get_height()/2,
                f'{amount:,.0f} KWD', va='center', fontweight='bold', fontsize=9)
    
    # 2. BO RF vs BW RF Pie Chart
    sheet_totals = [bo_total, bw_total]
    sheet_labels = ['BO RF', 'BW RF']
    sheet_colors = ['#2E86AB', '#A23B72']
    
    wedges, texts, autotexts = ax2.pie(sheet_totals, labels=sheet_labels, 
                                      autopct='%1.1f%%', colors=sheet_colors,
                                      startangle=90)
    ax2.set_title('📋 BO RF vs BW RF TOTAL SPENDING', fontsize=14, fontweight='bold')
    
    # 3. Currency Distribution
    currency_data = all_data.groupby('Currency')['Converted Amount (KWD)'].sum()
    currency_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFE66D']
    bars3 = ax3.bar(currency_data.index, currency_data.values, 
                   color=currency_colors[:len(currency_data)], alpha=0.8)
    
    for bar in bars3:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + total_spending*0.01,
                f'{height:,.0f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    ax3.set_title('💱 SPENDING BY CURRENCY', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Amount (KWD)')
    ax3.tick_params(axis='x', rotation=45)
    
    # 4. Department Spending by Sheet (Stacked Bar)
    if not dept_sheet_spending.empty:
        # Ensure we only use departments that exist in both sheets
        available_depts = total_by_dept_sorted['Department'].tolist()
        dept_sheet_spending_sorted = dept_sheet_spending.reindex(available_depts, fill_value=0)
        
        bars4 = dept_sheet_spending_sorted.plot(kind='bar', ax=ax4, color=['#2E86AB', '#A23B72'], alpha=0.8)
        ax4.set_title('🏢 SPENDING BY DEPARTMENT & SHEET', fontsize=14, fontweight='bold')
        ax4.set_ylabel('Amount (KWD)')
        ax4.legend(title='Sheet')
        ax4.tick_params(axis='x', rotation=45)
        ax4.grid(axis='y', alpha=0.3)
    
    # 5. Top 3 Departments Breakdown
    top_3_depts = total_by_dept_sorted.head(3)['Department'].tolist()
    top_3_data = all_data[all_data['Department'].isin(top_3_depts)]
    top_3_summary = top_3_data.groupby('Department')['Converted Amount (KWD)'].sum()
    
    bars5 = ax5.bar(range(len(top_3_summary)), top_3_summary.values,
                   color=colors[:3], alpha=0.8)
    
    ax5.set_title('🥇 TOP 3 DEPARTMENTS', fontsize=14, fontweight='bold')
    ax5.set_ylabel('Amount (KWD)')
    ax5.set_xticks(range(len(top_3_summary)))
    ax5.set_xticklabels(top_3_summary.index, rotation=45)
    ax5.grid(axis='y', alpha=0.3)
    
    for bar, amount in zip(bars5, top_3_summary.values):
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width()/2., height + total_spending*0.005,
                f'{amount:,.0f}', ha='center', va='bottom', fontweight='bold')
    
    # 6. KEY INSIGHTS SECTION
    ax6.axis('off')
    ax6.set_title('🔍 KEY BUSINESS INSIGHTS 2024', fontsize=16, fontweight='bold', color='#2E86AB', pad=20)
    
    # Calculate insights
    top_dept = total_by_dept_sorted.iloc[0]
    top_3_total = total_by_dept_sorted.head(3)['Converted Amount (KWD)'].sum()
    top_3_percentage = (top_3_total / total_spending) * 100
    
    # Year-over-Year comparison placeholder (you can add actual 2023 data if available)
    yoy_growth = "N/A"  # Placeholder for YoY analysis
    
    # Prepare insights text
    insights_text = [
        "🎯 ANSWER TO BUSINESS QUESTION:",
        f"• Highest Spending Department: {top_dept['Department']}",
        f"• Amount: {top_dept['Converted Amount (KWD)']:,.0f} KWD ({top_dept['Converted Amount (KWD)']/total_spending*100:.1f}% of total)",
        "",
        "📊 SPENDING CONCENTRATION:",
        f"• Top 3 departments account for {top_3_percentage:.1f}% of total spending",
        f"• BO RF is {bo_total/bw_total:.1f}x larger than BW RF",
        f"• {len(all_data['Currency'].unique())} currencies used across operations",
        "",
        "💡 RECOMMENDATIONS:",
        f"• Focus cost optimization efforts on {top_dept['Department']}",
        "• Review budget allocation strategy for 2025",
        "• Consider if current spending concentration aligns with business strategy"
    ]
    
    # Display insights text
    ax6.text(0.02, 0.95, '\n'.join(insights_text), transform=ax6.transAxes,
             fontsize=11, verticalalignment='top', linespacing=1.5,
             bbox=dict(boxstyle="round,pad=1", facecolor='lightblue', alpha=0.3),
             fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('department_comparison_2024.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\n✅ 2024 Comparison Dashboard saved as 'department_comparison_2024.png'")
    
    # Additional detailed analysis
    print("\n" + "="*70)
    print("📈 DETAILED DEPARTMENT ANALYSIS 2024")
    print("="*70)
    
    # Department transaction counts
    dept_transactions = all_data.groupby('Department').size()
    print("\n📊 TRANSACTION COUNT BY DEPARTMENT:")
    for dept in total_by_dept_sorted['Department']:
        count = dept_transactions.get(dept, 0)
        avg_spending = total_by_dept_sorted[total_by_dept_sorted['Department'] == dept]['Converted Amount (KWD)'].values[0] / count
        print(f"   {dept:25} {count:3d} transactions | Avg: {avg_spending:,.0f} KWD")
    
    # Currency analysis
    print(f"\n💱 CURRENCY BREAKDOWN:")
    for currency in all_data['Currency'].unique():
        currency_data = all_data[all_data['Currency'] == currency]
        total_currency = currency_data['Converted Amount (KWD)'].sum()
        percentage = (total_currency / total_spending) * 100
        print(f"   {currency}: {total_currency:,.0f} KWD ({percentage:.1f}%)")

if __name__ == "__main__":
    compare_2024_departments()