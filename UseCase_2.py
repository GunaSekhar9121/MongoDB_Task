import pandas as pd 
import json 
from Connection_sql import get_engine

with open('Flattening_Json/customer_activity.json','r') as f:
    raw = json.load(f)

df = pd.json_normalize(raw)
df_events = df[['customer_id','events']].explode('events')
df_events_1 = pd.json_normalize(df_events['events'])
df_events = df_events.reset_index(drop = True)
df_events_1 = df_events_1.reset_index(drop = True)
df_events = pd.concat([df_events.drop('events',axis=1),df_events_1],axis=1)

df_events['timestamp']=pd.to_datetime(df_events['timestamp'])
df_events['amount'] = pd.to_numeric(df_events['amount'],errors='coerce')
df_events.columns = [c.strip().upper() for c in df_events.columns]


df_events=df_events[~((df_events['TYPE']=='purchase')&((df_events['AMOUNT'].empty)|(df_events['AMOUNT']<0)))]
df_events=df_events.drop_duplicates(subset=["CUSTOMER_ID","TYPE","TIMESTAMP","PRODUCT_ID","ORDER_ID","AMOUNT"])
df_events =df_events.sort_values(['CUSTOMER_ID','TIMESTAMP']).reset_index(drop=True)
df_events=df_events.rename({'TYPE':'EVENT_TYPE'},axis=1)
#page_views = (df_events['TYPE'] == "page_view").groupby(df_events["CUSTOMER_ID"]).sum().rename("TOTAL_PAGE_VIEWS")()
page_views = (df_events['EVENT_TYPE']=="page_view").groupby(df_events['CUSTOMER_ID']).sum().rename("TOTAL_PAGE_VIEWS")
clicks = (df_events['EVENT_TYPE']=='click').groupby(df_events['CUSTOMER_ID']).sum().rename('TOTAL_CLICKS')
purchases = (df_events['EVENT_TYPE']=='purchase').groupby(df_events['CUSTOMER_ID']).sum().rename('TOTAL_PURCHASES')
spent = (

    df_events.loc[df_events['EVENT_TYPE']=='purchase',["CUSTOMER_ID","AMOUNT"]].groupby("CUSTOMER_ID")["AMOUNT"].sum(min_count=1).rename('TOTAL_SPENT')
)
df_summary = pd.concat([page_views, clicks, purchases, spent],axis=1).reset_index()
print(df_summary)
print(df_events)
engine = get_engine('MongoDb_Task')

df_events.to_sql('Customer_Events',con=engine,if_exists="replace")
df_summary.to_sql('Customer_Activity_Summary',con=engine,if_exists="replace")