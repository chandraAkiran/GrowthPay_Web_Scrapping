import pandas as pd
df = pd.read_parquet('adobeOne.parquet')
df.to_csv('adobeOne.csv')