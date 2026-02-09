import pandas as pd
import numpy as np

class SupplyChainAnalyzer:
    def __init__(self, df):
        self.df = df

    def calculate_abc_analysis(self):
        """
        ABC Analysis: Classifies inventory based on importance (Pareto Principle).
        - Group A: ~80% of revenue (Critical)
        - Group B: ~15% of revenue (Moderate)
        - Group C: ~5% of revenue (Low importance)
        """
        # Total revenue per product
        summary = self.df.groupby('Product').agg({
            'Daily_Demand': 'sum',
            'Unit_Cost': 'mean'
        }).reset_index()
        
        summary['Total_Revenue'] = summary['Daily_Demand'] * summary['Unit_Cost']
        summary = summary.sort_values(by='Total_Revenue', ascending=False)
        
        # Cumulative Percentages
        summary['Cumulative_Revenue'] = summary['Total_Revenue'].cumsum()
        summary['Revenue_Share'] = summary['Cumulative_Revenue'] / summary['Total_Revenue'].sum()
        
        # Categorization logic
        def categorize(x):
            if x <= 0.80: return 'A'
            elif x <= 0.95: return 'B'
            else: return 'C'
            
        summary['ABC_Class'] = summary['Revenue_Share'].apply(categorize)
        return summary

    def calculate_eoq(self):
        """
        EOQ (Economic Order Quantity) Calculation
        Formula: SQRT( (2 * Annual Demand * Ordering Cost) / (Unit Cost * Holding Rate) )
        """
        summary = self.df.groupby('Product').agg({
            'Daily_Demand': 'sum', # This represents annual demand (for 365 days)
            'Ordering_Cost': 'mean',
            'Unit_Cost': 'mean',
            'Holding_Cost_Rate': 'mean'
        }).reset_index()
        
        summary['Annual_Demand'] = summary['Daily_Demand']
        
        # EOQ Formula
        summary['EOQ'] = np.sqrt(
            (2 * summary['Annual_Demand'] * summary['Ordering_Cost']) / 
            (summary['Unit_Cost'] * summary['Holding_Cost_Rate'])
        ).astype(int)
        
        return summary