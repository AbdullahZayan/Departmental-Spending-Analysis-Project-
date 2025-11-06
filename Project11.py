import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

# Load and prepare Bwireless data
file_path = "MR 2023.xlsx"
print("Loading Bwireless 2023 data...")

# Load the data - adjust header row if needed based on exploration
bw_data = pd.read_excel(file_path, sheet_name='Bwireless 2023', header=0)
bw_data.columns = bw_data.columns.str.strip()

# Select and clean our data
selected_cols = ['Currency', 'PO Amount', 'Requesting Dept']
bw_df = bw_data[selected_cols].copy()
bw_df_clean = bw_df.dropna(subset=['PO Amount', 'Requesting Dept', 'Currency']).copy()

print(f"Currencies found: {bw_df_clean['Currency'].unique()}")
print(f"Departments found: {bw_df_clean['Requesting Dept'].unique()}")

# Exchange rates (same as before)
exchange_rates_to_kwd = {
    'KWD': 1.0, 'USD': 0.31, 'EUR': 0.34, 'AED': 0.085
}

bw_df_clean['Converted Amount (KWD)'] = bw_df_clean.apply(
    lambda row: row['PO Amount'] * exchange_rates_to_kwd.get(row['Currency'], 1.0), 
    axis=1
)

# Calculate department spending
bw_spending_by_dept = bw_df_clean.groupby('Requesting Dept', as_index=False)['Converted Amount (KWD)'].sum()
bw_spending_by_dept_sorted = bw_spending_by_dept.sort_values('Converted Amount (KWD)', ascending=False)

# Calculate currency breakdown
bw_currency_breakdown = bw_df_clean.groupby('Currency')['Converted Amount (KWD)'].sum()
bw_currency_original = bw_df_clean.groupby('Currency')['PO Amount'].sum()

# Create the dashboard
plt.style.use('seaborn-v0_8')
fig = plt.figure(figsize=(20, 15))
fig.suptitle('DEPARTMENT SPENDING ANALYSIS DASHBOARD - 2023', 
             fontsize=20, fontweight='bold', color='#2E86AB')

gs = GridSpec(3, 3, figure=fig, hspace=0.4, wspace=0.3)

# 1. MAIN BAR CHART - Department Spending
ax1 = fig.add_subplot(gs[0, :2])
colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A8EAE', '#8A9A5B', '#955F20']
bars = ax1.bar(bw_spending_by_dept_sorted['Requesting Dept'], 
               bw_spending_by_dept_sorted['Converted Amount (KWD)'],
               color=colors[:len(bw_spending_by_dept_sorted)], alpha=0.8, edgecolor='black', linewidth=1)

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 100,
             f'{height:,.0f} KWD', ha='center', va='bottom', fontweight='bold', fontsize=9)

ax1.set_title('TOTAL SPENDING BY DEPARTMENT (KWD)', fontsize=16, fontweight='bold', pad=20)
ax1.set_ylabel('Amount (KWD)', fontsize=12)
ax1.tick_params(axis='x', rotation=45)
ax1.grid(axis='y', alpha=0.3)

# 2. PIE CHART - Department Share
ax2 = fig.add_subplot(gs[0, 2])
wedges, texts, autotexts = ax2.pie(bw_spending_by_dept_sorted['Converted Amount (KWD)'],
                                   labels=bw_spending_by_dept_sorted['Requesting Dept'],
                                   autopct='%1.1f%%', colors=colors[:len(bw_spending_by_dept_sorted)],
                                   startangle=90, textprops={'fontsize': 8})
ax2.set_title('SPENDING DISTRIBUTION (%)', fontsize=16, fontweight='bold', pad=20)

# 3. CURRENCY BREAKDOWN
ax3 = fig.add_subplot(gs[1, 0])
currency_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
bars3 = ax3.bar(bw_currency_breakdown.index, bw_currency_breakdown.values, 
                color=currency_colors[:len(bw_currency_breakdown)])
ax3.set_title('SPENDING BY CURRENCY (Converted to KWD)', fontsize=14, fontweight='bold')
ax3.set_ylabel('Amount (KWD)')
for bar in bars3:
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height + 50,
             f'{height:,.0f}', ha='center', va='bottom', fontsize=9)

# 4. ORIGINAL CURRENCY AMOUNTS
ax4 = fig.add_subplot(gs[1, 1])
bars4 = ax4.bar(bw_currency_original.index, bw_currency_original.values, 
                color=currency_colors[:len(bw_currency_original)])
ax4.set_title('ORIGINAL CURRENCY AMOUNTS', fontsize=14, fontweight='bold')
ax4.set_ylabel('Original Amount')
for bar in bars4:
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height + 100,
             f'{height:,.0f}', ha='center', va='bottom', fontsize=9)

# 5. KEY INSIGHTS & ANALYSIS
ax5 = fig.add_subplot(gs[1, 2])
ax5.axis('off')

# Calculate insights
bw_total_spending = bw_spending_by_dept_sorted['Converted Amount (KWD)'].sum()
bw_top_dept_spending = bw_spending_by_dept_sorted.iloc[0]['Converted Amount (KWD)']
bw_top_percentage = (bw_top_dept_spending / bw_total_spending) * 100 if bw_total_spending > 0 else 0
bw_avg_spending = bw_spending_by_dept_sorted['Converted Amount (KWD)'].mean()

insights_text = [
    " KEY INSIGHTS:\n",
    " POSITIVE:",
    f"• {bw_spending_by_dept_sorted.iloc[0]['Requesting Dept']} leads spending",
    f"• {len(bw_currency_breakdown)} currencies used",
    f"• Clear departmental spending patterns\n",
    " STATISTICS:",
    f"• Total Spending: {bw_total_spending:,.0f} KWD",
    f"• Average per Dept: {bw_avg_spending:,.0f} KWD",
    f"• Departments: {len(bw_spending_by_dept_sorted)}",
    f"• Currencies: {len(bw_currency_breakdown)}",
    f"• Total Records: {len(bw_df_clean)}"
]

ax5.text(0.05, 0.95, '\n'.join(insights_text), transform=ax5.transAxes,
         fontsize=10, verticalalignment='top', 
         bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7),
         linespacing=1.5)

# 6. DEPARTMENT COMPARISON (Horizontal bars)
ax6 = fig.add_subplot(gs[2, :])
dept_names = bw_spending_by_dept_sorted['Requesting Dept']
amounts = bw_spending_by_dept_sorted['Converted Amount (KWD)']

y_pos = np.arange(len(dept_names))
bars6 = ax6.barh(y_pos, amounts, color=colors[:len(dept_names)], alpha=0.7)
ax6.set_yticks(y_pos)
ax6.set_yticklabels(dept_names, fontsize=10)
ax6.invert_yaxis()
ax6.set_xlabel('Amount (KWD)', fontsize=12)
ax6.set_title(' DEPARTMENT SPENDING RANKING', fontsize=16, fontweight='bold', pad=20)
ax6.grid(axis='x', alpha=0.3)

# Add value labels
for i, (bar, amount) in enumerate(zip(bars6, amounts)):
    ax6.text(amount + 100, bar.get_y() + bar.get_height()/2,
             f'{amount:,.0f} KWD', va='center', fontweight='bold', fontsize=9)

# Footer
plt.figtext(0.02, 0.02, f"Data Source: MR 2023.xlsx (Bwireless Sheet) |  Total Records: {len(bw_df_clean)} | "
                        f" Departments: {len(bw_spending_by_dept_sorted)}", 
            fontsize=9, style='italic', color='gray')

plt.tight_layout()
plt.savefig('bwireless_spending_dashboard.png', dpi=300, bbox_inches='tight')
plt.show()

print(" Bwireless dashboard saved as 'bwireless_spending_dashboard.png'")
print(f" Top spending department: {bw_spending_by_dept_sorted.iloc[0]['Requesting Dept']}")