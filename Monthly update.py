#ChatGPT and VS Code autofill and ChatGPT helped code and debug. I will cite where chatGPT is used for the first time (there is a lot of code used more than once) and autofill will be covered in the paper.
import os
import numpy
import requests
import json
import plotly.express as px
import pandas as pd
import schedule
from datetime import date


#I created a def so that it could be called by a yaml on a schedule on GitHub to update the data once a month
#the actual cron coding is in the monthyrunmain.yml which runs this code once each month on the 15th
def monthly_scrape():
    #read the csv and created a latest_date and year_today to compare to eachother and so that the code can always pull data from the current year even if it changes
    total_data = pd.read_csv('bls_data.csv')
    latest_date = pd.to_datetime(total_data['date'].max())
    year_today = date.today().year

    #I recall the data here using the same code as in the Final code draft.py using the current year as the start and end year
    headers1 = {'Content-type': 'application/json'}
    data1 = json.dumps({"seriesid": ['LNS14000000'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p1 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data1, headers=headers1)
    json_data1 = json.loads(p1.text)
    #you know the drill here. I convert it into a dataframe here, rename the value, remove M13, create a date variable and sort by date, I do this for each varaible I want to pull
    new1 = pd.DataFrame(json_data1['Results']['series'][0]['data'])
    new1 = new1.rename(columns={'value':'Unemployment Rate'}) #rename value
    new1 = new1[['year','period','Unemployment Rate']]
    new1 = new1[new1['period'] != 'M13'] #remove M13
    new1['date'] = pd.to_datetime(new1['year'].astype(str) + new1['period'].str[1:], format='%Y%m') #same as before autofilled by VS code
    new1 = new1.sort_values(by=['date'], ascending=[True]) #sort the data by the date

    #the next three blocks do the same thing as the first one. There are no comments on them as there is nothing new
    headers2 = {'Content-type': 'application/json'}
    data2 = json.dumps({"seriesid": ['CES0000000001'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p2 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data2, headers=headers2)
    json_data2 = json.loads(p2.text)
    new2 = pd.DataFrame(json_data2['Results']['series'][0]['data'])
    new2 = new2.rename(columns={'value':'Total Nonfarm Employment'})
    new2 = new2[['year','period','Total Nonfarm Employment']]
    new2 = new2[new2['period'] != 'M13']
    new2['date'] = pd.to_datetime(new2['year'].astype(str) + new2['period'].str[1:], format='%Y%m')
    new2 = new2.sort_values(by=['date'], ascending=[True])

    headers3 = {'Content-type': 'application/json'}
    data3 = json.dumps({"seriesid": ['CES0500000003'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p3 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data3, headers=headers3)
    json_data3 = json.loads(p3.text)
    new3 = pd.DataFrame(json_data3['Results']['series'][0]['data'])
    new3 = new3.rename(columns={'value':'Average Hourly Earnings'})
    new3 = new3[['year','period','Average Hourly Earnings']]
    new3 = new3[new3['period'] != 'M13']
    new3['date'] = pd.to_datetime(new3['year'].astype(str) + new3['period'].str[1:], format='%Y%m')
    new3 = new3.sort_values(by=['date'], ascending=[True])

    headers4 = {'Content-type': 'application/json'}
    data4 = json.dumps({"seriesid": ['CES0500000002'],"startyear":str(year_today), "endyear":str(year_today), "registrationkey":os.getenv('sk')})
    p4 = requests.post('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=data4, headers=headers4)
    json_data4 = json.loads(p4.text)
    new4 = pd.DataFrame(json_data4['Results']['series'][0]['data'])
    new4 = new4.rename(columns={'value':'Average Weekly Hours Worked'})
    new4 = new4[['year','period','Average Weekly Hours Worked']]
    new4 = new4[new4['period'] != 'M13']
    new4['date'] = pd.to_datetime(new4['year'].astype(str) + new4['period'].str[1:], format='%Y%m')
    new4 = new4.sort_values(by=['date'], ascending=[True])

    #once again I merge the data together and sort it
    new_data = pd.merge(new1, new2, on=['year', 'period', 'date'], how='inner')
    new_data = pd.merge(new_data, new3, on=['year', 'period', 'date'], how='inner')
    new_data = pd.merge(new_data, new4, on=['year', 'period', 'date'], how='inner')
    new_data = new_data.sort_values(by=['date'], ascending=[True])
    
    #here I take only the newest row, the .head function was suggested by ChatGPT to grab only the row we need
    new_data = new_data.head(1)

    #Here I convert the new variables into numerics so they match with the rest of the csv and I can use them for functions
    new_data['Unemployment Rate'] = pd.to_numeric(new_data['Unemployment Rate'],errors='coerce')#chatGPT suggested coerce to stop missing data from crashing the function
    new_data['Total Nonfarm Employment'] = pd.to_numeric(new_data['Total Nonfarm Employment'],errors='coerce')
    new_data['Average Hourly Earnings'] = pd.to_numeric(new_data['Average Hourly Earnings'],errors='coerce')
    new_data['Average Weekly Hours Worked'] = pd.to_numeric(new_data['Average Weekly Hours Worked'],errors='coerce')

    #drop duplicates for the total_data, sort it, and create a new_date variable so I can compare it to the most recent date in the csv
    total_data = total_data.drop_duplicates(subset=['year', 'period', 'date'], keep='last')
    total_data = total_data.sort_values(by=['date'], ascending=[True])
    new_data = new_data.head(1)
    new_date = new_data['date'].iloc[0] #ChatGPT used iloc to grab the top date avaible in new_data so it is the most recent date so we can compare it to the csv

    #here we check if the new_date gathered from new_data is greater than the last date in the csv
    if new_date > latest_date:
        #if it is then we use concat to combine the new_data dataframe into the total_data dataframe, VS code suggested concat I wanted to use merge (which is wrong)
        total_data = pd.concat([new_data, total_data], ignore_index=True)
        #remove duplicates to ensure that we don't add a month twice and sort
        total_data = total_data.sort_values(by=['date'], ascending=[True])
        total_data = total_data.drop_duplicates(subset=['year', 'period', 'date'], keep='last')
        #save it over the old csv
        total_data.to_csv('bls_data.csv', index=False)
        #tell the user that the new data has been added
        print("New data has been added to bls_data.csv")
    else:
        #if the date is not greater than, then there is no new data to add so we print that there is no new data
        print("No new data available. bls_data.csv is up to date.")
if __name__ == "__main__": #chat gpt #I had no idea how to interact with github at all, this line was coded by chat which told me that if I did not have this that it would not be able to run in GitHub
    monthly_scrape()
