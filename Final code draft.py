import os
import numpy
import requests
import json
import plotly.express as px
import pandas as pd

#Unemployment
headers1 = {'Content-type': 'application/json'}
data1 = json.dumps({"seriesid": ['LNS14000000'],"startyear":"2020", "endyear":"2026", 'registrationkey': os.getenv('sk')})#chat
p1 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data1, headers=headers1, timeout=30)
json_data1 = json.loads(p1.text)
unemployment_data = pd.DataFrame(json_data1['Results']['series'][0]['data'])
unemployment_data = unemployment_data.rename(columns={'value':'Unemployment Rate'})
unemployment_data = unemployment_data[['year','period','Unemployment Rate']]
unemployment_data = unemployment_data.sort_values(by=['year', 'period'], ascending=[True, True])


#Total Nonfarm Employment
headers2 = {'Content-type': 'application/json'}
data2 = json.dumps({"seriesid": ['CES0000000001'],"startyear":"2020", "endyear":"2026",'registrationkey': os.getenv('sk')})
p2 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data2, headers=headers2, timeout=30)
json_data2 = json.loads(p2.text)
nonfarm_employment_data = pd.DataFrame(json_data2['Results']['series'][0]['data'])
nonfarm_employment_data = nonfarm_employment_data.rename(columns={'value':'Total Nonfarm Employment'})
nonfarm_employment_data = nonfarm_employment_data[['year','period','Total Nonfarm Employment']]
nonfarm_employment_data = nonfarm_employment_data.sort_values(by=['year', 'period'], ascending=[True, True])

#Hourly earnings average
headers3 = {'Content-type': 'application/json'}
data3 = json.dumps({"seriesid": ['CES0500000003'],"startyear":"2020", "endyear":"2026",'registrationkey': os.getenv('sk')})
p3 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data3, headers=headers3, timeout=30)
json_data3 = json.loads(p3.text)
hourly_earnings_data = pd.DataFrame(json_data3['Results']['series'][0]['data'])
hourly_earnings_data = hourly_earnings_data.rename(columns={'value':'Hourly Earnings'})
hourly_earnings_data = hourly_earnings_data[['year','period','Hourly Earnings']]
hourly_earnings_data = hourly_earnings_data.sort_values(by=['year', 'period'], ascending=[True, True])

#Hours worked average weekly
headers4 = {'Content-type': 'application/json'}
data4 = json.dumps({"seriesid": ['CES0500000002'],"startyear":"2020", "endyear":"2026",'registrationkey': os.getenv('sk')})
p4 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data4, headers=headers4, timeout=30)
json_data4 = json.loads(p4.text)
hours_worked_data = pd.DataFrame(json_data4['Results']['series'][0]['data'])
hours_worked_data = hours_worked_data.rename(columns={'value':'Average Weekly Hours Worked'})
hours_worked_data = hours_worked_data[['year','period','Average Weekly Hours Worked']]
hours_worked_data = hours_worked_data.sort_values(by=['year', 'period'], ascending=[True, True])



total_data = pd.merge(unemployment_data, nonfarm_employment_data, on=['year', 'period'], how='outer')
total_data = pd.merge(total_data, hourly_earnings_data, on=['year', 'period'], how='outer')
total_data = pd.merge(total_data, hours_worked_data, on=['year', 'period'], how='outer')
total_data['unemployment_rate'] = pd.to_numeric(total_data['Unemployment Rate'],errors='coerce')
total_data['total_nonfarm_employment'] = pd.to_numeric(total_data['Total Nonfarm Employment'],errors='coerce')
total_data['hourly_earnings'] = pd.to_numeric(total_data['Hourly Earnings'],errors='coerce')
total_data['average_weekly_hours_worked'] = pd.to_numeric(total_data['Average Weekly Hours Worked'],errors='coerce')
total_data = total_data.drop_duplicates(subset=['year', 'period'], keep='last')
total_data =total_data[total_data['period'] != 'M13'] #AI Help
total_data = total_data.sort_values(by=['year', 'period'], ascending=[True, True])
total_data['date'] = pd.to_datetime(total_data['year'].astype(str) + total_data['period'].str[1:], format='%Y%m')
total_data.to_csv('bls_data.csv', index=False)
print("Data has been successfully retrieved and saved to bls_data.csv")
