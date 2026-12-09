import os
import numpy
import requests
import json
import plotly.express as px
import pandas as pd
import schedule
from datetime import date



def monthly_scrape():
    total_data = pd.read_csv('bls_data.csv')
    latest_date = pd.to_datetime(total_data['date'].max())
    year_today = date.today().year
    headers1 = {'Content-type': 'application/json'}
    data1 = json.dumps({"seriesid": ['LNS14000000'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p1 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data1, headers=headers1)
    json_data1 = json.loads(p1.text)
    new1 = pd.DataFrame(json_data1['Results']['series'][0]['data'])
    new1 = new1.rename(columns={'value':'Unemployment Rate'})
    new1 = new1[['year','period','Unemployment Rate']]
    new1 = new1[new1['period'] != 'M13'] #AI Help
    new1['date'] = pd.to_datetime(new1['year'].astype(str) + new1['period'].str[1:], format='%Y%m')
    new1 = new1.sort_values(by=['date'], ascending=[False])

    headers2 = {'Content-type': 'application/json'}
    data2 = json.dumps({"seriesid": ['CES0000000001'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p2 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data2, headers=headers2)
    json_data2 = json.loads(p2.text)
    new2 = pd.DataFrame(json_data2['Results']['series'][0]['data'])
    new2 = new2.rename(columns={'value':'Total Nonfarm Employment'})
    new2 = new2[['year','period','Total Nonfarm Employment']]
    new2 = new2[new2['period'] != 'M13'] #AI Help
    new2['date'] = pd.to_datetime(new2['year'].astype(str) + new2['period'].str[1:], format='%Y%m')
    new2 = new2.sort_values(by=['date'], ascending=[False])

    headers3 = {'Content-type': 'application/json'}
    data3 = json.dumps({"seriesid": ['CES0500000003'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p3 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data3, headers=headers3)
    json_data3 = json.loads(p3.text)
    new3 = pd.DataFrame(json_data3['Results']['series'][0]['data'])
    new3 = new3.rename(columns={'value':'Hourly Earnings'})
    new3 = new3[['year','period','Hourly Earnings']]
    new3 = new3[new3['period'] != 'M13'] #AI Help
    new3['date'] = pd.to_datetime(new3['year'].astype(str) + new3['period'].str[1:], format='%Y%m')
    new3 = new3.sort_values(by=['date'], ascending=[False])

    headers4 = {'Content-type': 'application/json'}
    data4 = json.dumps({"seriesid": ['CES0500000002'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p4 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data4, headers=headers4)
    json_data4 = json.loads(p4.text)
    new4 = pd.DataFrame(json_data4['Results']['series'][0]['data'])
    new4 = new4.rename(columns={'value':'Average Weekly Hours Worked'})
    new4 = new4[['year','period','Average Weekly Hours Worked']]
    new4 = new4[new4['period'] != 'M13'] #AI Help
    new4['date'] = pd.to_datetime(new4['year'].astype(str) + new4['period'].str[1:], format='%Y%m')
    new4 = new4.sort_values(by=['date'], ascending=[False])

    new_data = pd.merge(new1, new2, on=['year', 'period', 'date'], how='inner')
    new_data = pd.merge(new_data, new3, on=['year', 'period', 'date'], how='inner')
    new_data = pd.merge(new_data, new4, on=['year', 'period', 'date'], how='inner')
    new_data = new_data.sort_values(by=['date'], ascending=[False])
    new_data = new_data.head(1) #Chat

    new_data['unemployment_rate'] = pd.to_numeric(new_data['Unemployment Rate'],errors='coerce')
    new_data['total_nonfarm_employment'] = pd.to_numeric(new_data['Total Nonfarm Employment'],errors='coerce')
    new_data['hourly_earnings'] = pd.to_numeric(new_data['Hourly Earnings'],errors='coerce')
    new_data['average_weekly_hours_worked'] = pd.to_numeric(new_data['Average Weekly Hours Worked'],errors='coerce')
    total_data = total_data.drop_duplicates(subset=['year', 'period', 'date'], keep='last')
    total_data = total_data.sort_values(by=['date'], ascending=[False])
    new_data = new_data.head(1)
    new_date = new_data['date'].iloc[0] #Chat
    if new_date > latest_date:
        total_data = pd.concat([new_data, total_data], ignore_index=True)
        total_data = total_data.sort_values(by=['date'], ascending=[False])
        total_data = total_data.drop_duplicates(subset=['year', 'period', 'date'], keep='last')
        total_data.to_csv('bls_data.csv', index=False)
        print("New data has been added to bls_data.csv")
    else:
        print("No new data available. bls_data.csv is up to date.")
if __name__ == "__main__": #chat gpt
    monthly_scrape()
