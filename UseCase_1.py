import pandas as pd 
import json 
from Connection_sql import get_engine

with open('/Users/gunasekharsiddabathuni/env/Flattening_Json/customer_profiles.json','r') as f:
    raw = json.load(f)

df = pd.json_normalize(raw,meta = [
                       ['address','city'],
                       ['address','country'],
                       ['address','pincode']
]
                       )
df.columns = ['CUSTOMER_ID','NAME','EMAIL','PHONE','LOYALTY_POINTS','CITY','STATE','PINCODE']


#checking if null values are present in the dataframe or not 
nulls_count = df.isnull().sum()
#print(nulls_count)

#There are no null values in the dataset
result_df = df[['CUSTOMER_ID','NAME','EMAIL','PHONE','CITY','LOYALTY_POINTS']].copy()
print(result_df)

engine = get_engine('MongoDb_Task')

result_df.to_sql('customers',con=engine,if_exists='replace')
