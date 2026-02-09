import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_supply_chain_data():
    # Set seed for reproducibility
    np.random.seed(42)
    
    # 1. Product Catalog (SKU - Stock Keeping Unit)
    # Translated product names to English
    products = ['Industrial Valve', 'Hydraulic Pump', 'Control Board', 'Sensor Module', 'Steel Connection']
    categories = ['Mechanical', 'Mechanical', 'Electronic', 'Electronic', 'Hardware']
    unit_costs = [150, 450, 1200, 300, 25]  # Unit cost ($)
    holding_costs = [0.15, 0.10, 0.05, 0.08, 0.20] # Holding cost rate (%)

    # 2. Generate Last 1 Year of Sales/Demand Data
    data = []
    start_date = datetime.now() - timedelta(days=365)
    
    for i, product in enumerate(products):
        # Generate 365 days of data for each product
        for day in range(365):
            date = start_date + timedelta(days=day)
            
            # Add Seasonality and Trend (Industrial Eng. touch)
            # Simulation: Demand drops on weekends, increases in winter, etc.
            base_demand = np.random.poisson(20) # Average 20 orders
            seasonality = 5 * np.sin(2 * np.pi * day / 365) # Annual fluctuation
            trend = day * 0.01 # Slight upward trend
            
            daily_demand = max(0, int(base_demand + seasonality + trend))
            
            data.append({
                'Date': date,
                'Product': product,
                'Category': categories[i],
                'Daily_Demand': daily_demand,
                'Unit_Cost': unit_costs[i],
                'Holding_Cost_Rate': holding_costs[i],
                'Ordering_Cost': 50 # Fixed cost per order ($)
            })
            
    df = pd.DataFrame(data)
    return df

if __name__ == "__main__":
    df = generate_supply_chain_data()
    df.to_csv("supply_chain_data.csv", index=False)
    print("Dataset successfully created: supply_chain_data.csv")