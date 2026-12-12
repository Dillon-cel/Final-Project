#ChatGPT and VS Code autofill and ChatGPT helped code and debug. I will cite where chatGPT is used and autofill will be covered in the paper.
import os
import numpy
import requests
import json
import plotly.express as px
import pandas as pd
#https://www.bls.gov/developers/api_python.htm
#Gather Unemployment data, the outline for these imports was taken from the bureau of labor statistics sample api import code
headers1 = {'Content-type': 'application/json'}
data1 = json.dumps({"seriesid": ['LNS14000000'],"startyear":"2020", "endyear":"2026", 'registrationkey': os.getenv('sk')})#chat suggested using the github secret to hide my key which I just published to the public in the first iteration
p1 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data1, headers=headers1, timeout=30) #this was recomended by chatGPT when debugging to prevent issues if one variable has new data and other don't so it doesn't hang until crashing
json_data1 = json.loads(p1.text)

#convert it into a dataframe and change the name of value to Unemployment rate
unemployment_data = pd.DataFrame(json_data1['Results']['series'][0]['data'])
unemployment_data = unemployment_data.rename(columns={'value':'Unemployment Rate'})
unemployment_data = unemployment_data[['year','period','Unemployment Rate']]

#sort the data by year and period
unemployment_data = unemployment_data.sort_values(by=['year', 'period'], ascending=[True, True])


#Gather Nonfarm Employment
headers2 = {'Content-type': 'application/json'}
data2 = json.dumps({"seriesid": ['CES0000000001'],"startyear":"2020", "endyear":"2026",'registrationkey': os.getenv('sk')})
p2 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data2, headers=headers2, timeout=30)
json_data2 = json.loads(p2.text)

#convert it into a dataframe and rename value to Total Nonfarm Employment
nonfarm_employment_data = pd.DataFrame(json_data2['Results']['series'][0]['data'])
nonfarm_employment_data = nonfarm_employment_data.rename(columns={'value':'Total Nonfarm Employment'})
nonfarm_employment_data = nonfarm_employment_data[['year','period','Total Nonfarm Employment']]
#sort the data by year and period
nonfarm_employment_data = nonfarm_employment_data.sort_values(by=['year', 'period'], ascending=[True, True])

#Gather hourly earnings average
headers3 = {'Content-type': 'application/json'}
data3 = json.dumps({"seriesid": ['CES0500000003'],"startyear":"2020", "endyear":"2026",'registrationkey': os.getenv('sk')})
p3 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data3, headers=headers3, timeout=30)
json_data3 = json.loads(p3.text)

#convert it into a dataframe and rename value to hourly earnings
hourly_earnings_data = pd.DataFrame(json_data3['Results']['series'][0]['data'])
hourly_earnings_data = hourly_earnings_data.rename(columns={'value':'Average Hourly Earnings'})
hourly_earnings_data = hourly_earnings_data[['year','period','Average Hourly Earnings']]

#sort data by year and period
hourly_earnings_data = hourly_earnings_data.sort_values(by=['year', 'period'], ascending=[True, True])

#Gather hours worked average weekly
headers4 = {'Content-type': 'application/json'}
data4 = json.dumps({"seriesid": ['CES0500000002'],"startyear":"2020", "endyear":"2026",'registrationkey': os.getenv('sk')})
p4 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data4, headers=headers4, timeout=30)
json_data4 = json.loads(p4.text)

#convert it into a dataframe and rename value to Average Weekly Hours worked
hours_worked_data = pd.DataFrame(json_data4['Results']['series'][0]['data'])
hours_worked_data = hours_worked_data.rename(columns={'value':'Average Weekly Hours Worked'})
hours_worked_data = hours_worked_data[['year','period','Average Weekly Hours Worked']]

#sort data by year and period
hours_worked_data = hours_worked_data.sort_values(by=['year', 'period'], ascending=[True, True])


#this code merges the before data frames into one with period, year, unemployment, nonfarm employment, hourly earnings, and hours worked data
total_data = pd.merge(unemployment_data, nonfarm_employment_data, on=['year', 'period'], how='outer')
total_data = pd.merge(total_data, hourly_earnings_data, on=['year', 'period'], how='outer')
total_data = pd.merge(total_data, hours_worked_data, on=['year', 'period'], how='outer')

#I then needed to turn the strings into numeric data so I could use it for calculations and grahing
total_data['Unemployment Rate'] = pd.to_numeric(total_data['Unemployment Rate'],errors='coerce') #chatGPT suggested using Coerce for errors to prevent type errors
total_data['Total Nonfarm Employment'] = pd.to_numeric(total_data['Total Nonfarm Employment'],errors='coerce')
total_data['Average Hourly Earnings'] = pd.to_numeric(total_data['Average Hourly Earnings'],errors='coerce')
total_data['Average Weekly Hours Worked'] = pd.to_numeric(total_data['Average Weekly Hours Worked'],errors='coerce')

#I then needed to remove period M13 yearly averages and needed to drop duplicates
total_data = total_data.drop_duplicates(subset=['year', 'period'], keep='last')
total_data =total_data[total_data['period'] != 'M13'] #ChatGPT suggested M13 to not mess with the rest and I agreed that it would be very difficult to work with it otherwise


#added a date function to help with the monthly update function and making visuals
total_data['date'] = pd.to_datetime(total_data['year'].astype(str) + total_data['period'].str[1:], format='%Y%m') #VS code autofilled the creation of the date
total_data = total_data.sort_values(by=['date'], ascending=[True])

#save as a CSV to GitHub
total_data.to_csv('bls_data.csv', index=False)
print("Data has been successfully retrieved and saved to bls_data.csv")
