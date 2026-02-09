import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np

def train_forecast_model(df, product_name):
    """
    Predicts demand for the next 30 days using Linear Regression for a specific product.
    """
    product_df = df[df['Product'] == product_name].copy()
    
    # Convert dates to ordinal numbers for regression
    product_df['Date_Ordinal'] = pd.to_datetime(product_df['Date']).apply(lambda date: date.toordinal())
    
    X = product_df[['Date_Ordinal']]
    y = product_df['Daily_Demand']
    
    # Train the model
    model = LinearRegression()
    model.fit(X, y)
    
    # Generate future dates (next 30 days)
    last_date = product_df['Date'].max()
    future_dates = [last_date + pd.Timedelta(days=x) for x in range(1, 31)]
    future_ordinals = [[d.toordinal()] for d in future_dates]
    
    # Fix for sklearn warning: Provide feature names
    future_X = pd.DataFrame(future_ordinals, columns=['Date_Ordinal'])
    
    predictions = model.predict(future_X)
    
    return pd.DataFrame({
        'Date': future_dates,
        'Predicted_Demand': predictions
    })