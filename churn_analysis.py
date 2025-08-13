import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# PwC Colors
ORANGE = '#FF6600'
DARK_BLUE = '#003366'
LIGHT_BLUE = '#0066CC'

def load_data():
    """Load the churn dataset."""
    print("Loading dataset...")
    
    # Try to find the Excel file
    excel_files = [f for f in os.listdir('.') if f.endswith('.xlsx')]
    
    if not excel_files:
        print("❌ No Excel file found!")
        print("Please put your churn dataset (.xlsx file) in this folder.")
        return None
    
    try:
        # Use the first Excel file found
        filename = excel_files[0]
        print(f"Found file: {filename}")
        
        # Try different sheet names
        try:
            df = pd.read_excel(filename, sheet_name='01 Churn-Dataset')
        except:
            df = pd.read_excel(filename)
        
        print(f"✅ Data loaded! Shape: {df.shape}")
        return df
    
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return None

def clean_data(df):
    """Clean and prepare the data."""
    print("Cleaning data...")
    
    # Convert TotalCharges to numbers
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
    df['TotalCharges'].fillna(0, inplace=True)
    
    # Create binary churn (1 = Yes, 0 = No)
    df['Churn_Binary'] = df['Churn'].map({'Yes': 1, 'No': 0})
    
    print("✅ Data cleaned!")
    return df

def create_charts(df):
    """Create all the charts."""
    print("Creating charts...")
    
    # Create results folder
    os.makedirs('results', exist_ok=True)
    
    # Chart 1: Basic Overview
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('PwC Customer Churn Analysis', fontsize=16, color=DARK_BLUE, fontweight='bold')
    
    # Churn pie chart
    churn_counts = df['Churn'].value_counts()
    axes[0,0].pie(churn_counts.values, labels=churn_counts.index, autopct='%1.1f%%', 
                  colors=[LIGHT_BLUE, ORANGE])
    axes[0,0].set_title('Churn Distribution')
    
    # Contract vs Churn
    contract_churn = pd.crosstab(df['Contract'], df['Churn'])
    contract_churn.plot(kind='bar', ax=axes[0,1], color=[LIGHT_BLUE, ORANGE])
    axes[0,1].set_title('Churn by Contract Type')
    axes[0,1].tick_params(axis='x', rotation=45)
    
    # Monthly charges by churn
    df[df['Churn'] == 'No']['MonthlyCharges'].hist(alpha=0.7, bins=20, color=LIGHT_BLUE, 
                                                   label='Retained', ax=axes[1,0])
    df[df['Churn'] == 'Yes']['MonthlyCharges'].hist(alpha=0.7, bins=20, color=ORANGE, 
                                                    label='Churned', ax=axes[1,0])
    axes[1,0].set_title('Monthly Charges Distribution')
    axes[1,0].set_xlabel('Monthly Charges ($)')
    axes[1,0].legend()
    
    # Payment method vs churn
    payment_churn = pd.crosstab(df['PaymentMethod'], df['Churn'])
    payment_churn.plot(kind='bar', ax=axes[1,1], color=[LIGHT_BLUE, ORANGE])
    axes[1,1].set_title('Churn by Payment Method')
    axes[1,1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('results/churn_overview.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Chart 2: Advanced Analysis
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('PwC Churn Analysis - Detailed Insights', fontsize=16, color=DARK_BLUE, fontweight='bold')
    
    # Internet service churn rates
    internet_churn = pd.crosstab(df['InternetService'], df['Churn'], normalize='index') * 100
    internet_churn['Yes'].plot(kind='bar', ax=axes[0,0], color=ORANGE)
    axes[0,0].set_title('Churn Rate by Internet Service')
    axes[0,0].set_ylabel('Churn Rate (%)')
    axes[0,0].tick_params(axis='x', rotation=0)
    
    # Tenure vs churn
    df.boxplot(column='tenure', by='Churn', ax=axes[0,1])
    axes[0,1].set_title('Tenure by Churn Status')
    
    # Senior citizen impact
    senior_churn = df.groupby('SeniorCitizen')['Churn_Binary'].mean() * 100
    senior_churn.plot(kind='bar', ax=axes[1,0], color=[LIGHT_BLUE, ORANGE])
    axes[1,0].set_title('Churn Rate by Senior Citizen Status')
    axes[1,0].set_ylabel('Churn Rate (%)')
    axes[1,0].set_xticklabels(['No', 'Yes'], rotation=0)
    
    # Partner impact
    partner_churn = df.groupby('Partner')['Churn_Binary'].mean() * 100
    partner_churn.plot(kind='bar', ax=axes[1,1], color=[ORANGE, LIGHT_BLUE])
    axes[1,1].set_title('Churn Rate by Partner Status')
    axes[1,1].set_ylabel('Churn Rate (%)')
    axes[1,1].tick_params(axis='x', rotation=0)
    
    plt.tight_layout()
    plt.savefig('results/detailed_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✅ Charts saved to 'results' folder!")

def print_insights(df):
    """Print key business insights."""
    print("\n" + "="*50)
    print("📊 KEY BUSINESS INSIGHTS")
    print("="*50)
    
    # Basic stats
    total_customers = len(df)
    churned = df['Churn_Binary'].sum()
    churn_rate = (churned / total_customers) * 100
    
    print(f"Total Customers: {total_customers:,}")
    print(f"Churned Customers: {churned:,}")
    print(f"Overall Churn Rate: {churn_rate:.1f}%")
    
    # Contract insights
    print(f"\n💼 CONTRACT INSIGHTS:")
    contract_rates = df.groupby('Contract')['Churn_Binary'].mean() * 100
    for contract, rate in contract_rates.items():
        print(f"   {contract}: {rate:.1f}% churn rate")
    
    # Payment insights
    print(f"\n💳 PAYMENT METHOD INSIGHTS:")
    payment_rates = df.groupby('PaymentMethod')['Churn_Binary'].mean() * 100
    highest_risk = payment_rates.idxmax()
    lowest_risk = payment_rates.idxmin()
    print(f"   Highest risk: {highest_risk} ({payment_rates[highest_risk]:.1f}%)")
    print(f"   Lowest risk: {lowest_risk} ({payment_rates[lowest_risk]:.1f}%)")
    
    # Financial impact
    revenue_lost = df[df['Churn'] == 'Yes']['TotalCharges'].sum()
    avg_monthly_churned = df[df['Churn'] == 'Yes']['MonthlyCharges'].mean()
    
    print(f"\n💰 FINANCIAL IMPACT:")
    print(f"   Total revenue lost: ${revenue_lost:,.2f}")
    print(f"   Average monthly charge (churned): ${avg_monthly_churned:.2f}")
    
    # Recommendations
    print(f"\n🎯 TOP RECOMMENDATIONS:")
    print(f"   1. Focus on month-to-month contract customers")
    print(f"   2. Migrate customers away from electronic check payments")
    print(f"   3. Create retention programs for high monthly charge customers")
    print(f"   4. Improve service quality for fiber optic customers")
    
    print("="*50)

def main():
    """Run the complete analysis."""
    print("🚀 Starting PwC Customer Churn Analysis...")
    print("="*50)
    
    # Load data
    df = load_data()
    if df is None:
        return
    
    # Clean data
    df = clean_data(df)
    
    # Create visualizations
    create_charts(df)
    
    # Show insights
    print_insights(df)
    
    print(f"\n✅ Analysis complete! Check the 'results' folder for charts.")

if __name__ == "__main__":
    main()
