import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

# Load and prepare the data (using your working code)
file_path = "MR 2023.xlsx"
data = pd.read_excel(file_path, sheet_name='Bonline 2023', header=0)
data.columns = data.columns.str.strip()

selected_cols = ['Currency', 'PO Amount', 'Requesting Dept']
df = data[selected_cols].copy()
df_clean = df.dropna(subset=['PO Amount', 'Requesting Dept', 'Currency']).copy()

# Exchange rates (update with current rates if needed)
exchange_rates_to_kwd = {
    'KWD': 1.0, 'USD': 0.31, 'EUR': 0.34, 'AED': 0.085
}

df_clean['Converted Amount (KWD)'] = df_clean.apply(
    lambda row: row['PO Amount'] * exchange_rates_to_kwd.get(row['Currency'], 1.0), 
    axis=1
)

# Calculate department spending
spending_by_dept = df_clean.groupby('Requesting Dept', as_index=False)['Converted Amount (KWD)'].sum()
spending_by_dept_sorted = spending_by_dept.sort_values('Converted Amount (KWD)', ascending=False)

# Calculate currency breakdown
currency_breakdown = df_clean.groupby('Currency')['Converted Amount (KWD)'].sum()
currency_original = df_clean.groupby('Currency')['PO Amount'].sum()

# Create the dashboard
plt.style.use('seaborn-v0_8')  # Professional style
fig = plt.figure(figsize=(20, 15))
fig.suptitle('DEPARTMENT SPENDING ANALYSIS DASHBOARD - 2023', 
             fontsize=20, fontweight='bold', color='#2E86AB')

# Use GridSpec for better layout control
gs = GridSpec(3, 3, figure=fig, hspace=0.4, wspace=0.3)

# 1. MAIN BAR CHART - Department Spending
ax1 = fig.add_subplot(gs[0, :2])
colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A8EAE']
bars = ax1.bar(spending_by_dept_sorted['Requesting Dept'], 
               spending_by_dept_sorted['Converted Amount (KWD)'],
               color=colors, alpha=0.8, edgecolor='black', linewidth=1)

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height + 500,
             f'{height:,.0f} KWD', ha='center', va='bottom', fontweight='bold')

ax1.set_title('TOTAL SPENDING BY DEPARTMENT (KWD)', fontsize=16, fontweight='bold', pad=20)
ax1.set_ylabel('Amount (KWD)', fontsize=12)
ax1.tick_params(axis='x', rotation=45)
ax1.grid(axis='y', alpha=0.3)

# 2. PIE CHART - Department Share
ax2 = fig.add_subplot(gs[0, 2])
wedges, texts, autotexts = ax2.pie(spending_by_dept_sorted['Converted Amount (KWD)'],
                                   labels=spending_by_dept_sorted['Requesting Dept'],
                                   autopct='%1.1f%%', colors=colors,
                                   startangle=90, textprops={'fontsize': 10})
ax2.set_title('SPENDING DISTRIBUTION (%)', fontsize=16, fontweight='bold', pad=20)

# 3. CURRENCY BREAKDOWN
ax3 = fig.add_subplot(gs[1, 0])
currency_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
bars3 = ax3.bar(currency_breakdown.index, currency_breakdown.values, color=currency_colors)
ax3.set_title('SPENDING BY CURRENCY (Converted to KWD)', fontsize=14, fontweight='bold')
ax3.set_ylabel('Amount (KWD)')
for bar in bars3:
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height + 200,
             f'{height:,.0f}', ha='center', va='bottom')

# 4. ORIGINAL CURRENCY AMOUNTS
ax4 = fig.add_subplot(gs[1, 1])
bars4 = ax4.bar(currency_original.index, currency_original.values, color=currency_colors)
ax4.set_title('ORIGINAL CURRENCY AMOUNTS', fontsize=14, fontweight='bold')
ax4.set_ylabel('Original Amount')
for bar in bars4:
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height + 1000,
             f'{height:,.0f}', ha='center', va='bottom')

# 5. KEY INSIGHTS & POSITIVE/NEGATIVE ANALYSIS
ax5 = fig.add_subplot(gs[1, 2])
ax5.axis('off')  # Turn off axis for text box

# Calculate insights
total_spending = spending_by_dept_sorted['Converted Amount (KWD)'].sum()
it_spending = spending_by_dept_sorted.iloc[0]['Converted Amount (KWD)']
it_percentage = (it_spending / total_spending) * 100
avg_spending = spending_by_dept_sorted['Converted Amount (KWD)'].mean()

insights_text = [
    " KEY INSIGHTS:\n",
    f"POSITIVE:\n",
    f"• IT leads spending ({it_percentage:.1f}% of total)",
    f"• Clear spending hierarchy established",
    f"• Multiple currency usage shows flexibility\n",
    f" WATCH OUT:\n", 
    f"• Large gap between top 3 and others",
    f"• Core Networks very close to IT (#2)",
    f"• 62% of spending by top 2 departments\n",
    f"STATISTICS:",
    f"• Total Spending: {total_spending:,.0f} KWD",
    f"• Average per Dept: {avg_spending:,.0f} KWD",
    f"• Departments: {len(spending_by_dept_sorted)}",
    f"• Currencies Used: {len(currency_breakdown)}"
]

ax5.text(0.05, 0.95, '\n'.join(insights_text), transform=ax5.transAxes,
         fontsize=11, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))

# 6. DEPARTMENT COMPARISON (Horizontal bars)
ax6 = fig.add_subplot(gs[2, :])
dept_names = spending_by_dept_sorted['Requesting Dept']
amounts = spending_by_dept_sorted['Converted Amount (KWD)']

# Create horizontal bars
y_pos = np.arange(len(dept_names))
bars6 = ax6.barh(y_pos, amounts, color=colors, alpha=0.7)
ax6.set_yticks(y_pos)
ax6.set_yticklabels(dept_names)
ax6.invert_yaxis()  # Highest value at top
ax6.set_xlabel('Amount (KWD)')
ax6.set_title('🏆 DEPARTMENT SPENDING RANKING', fontsize=16, fontweight='bold')
ax6.grid(axis='x', alpha=0.3)

# Add value labels
for i, (bar, amount) in enumerate(zip(bars6, amounts)):
    ax6.text(amount + 500, bar.get_y() + bar.get_height()/2,
             f'{amount:,.0f} KWD', va='center', fontweight='bold')

# Add some summary statistics
plt.figtext(0.02, 0.02, f" Data Source: MR 2023.xlsx | 📊 Total Records: {len(df_clean)} | "
                        f" Departments: {len(spending_by_dept_sorted)}", 
            fontsize=10, style='italic')

plt.tight_layout()
plt.savefig('department_spending_dashboard.png', dpi=300, bbox_inches='tight')
plt.show()

print("Dashboard saved as 'department_spending_dashboard.png'")
print("Key Finding: IT Department spends the most money!")