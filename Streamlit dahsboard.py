import os
import numpy
import requests
import json
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import schedule
from datetime import date
import streamlit as st
from plotly.subplots import make_subplots
#ChatGPT and VS Code autofill and ChatGPT helped code and debug. I will cite where chatGPT is used and autofill will be covered in the paper.
#https://www.geeksforgeeks.org/python/a-beginners-guide-to-streamlit/
#https://plotly.com/python/getting-started/
#here I set up the look of the page, title, subheader, and open the csv
st.set_page_config(layout="wide")
total_data = pd.read_csv('bls_data.csv')
st.title("Dillon's Epic Economics Dashboard")
st.caption("(worthy of an A)")
#created a new variable for date as a time and month year for the chart
total_data['date'] = pd.to_datetime(total_data['date'])
total_data['M-Y'] = total_data['date'].dt.strftime('%B %Y')#ChatGPT turned it into a string for month and year

#I want to make a new variable here which will be average weekly earnings by multiplying average hours a week and hourly wage
total_data['Average Weekly Income'] = total_data['Average Hourly Earnings'] * total_data['Average Weekly Hours Worked']

#wanted to create a few frames to show what the latest data is saying
latest = total_data.sort_values('date').iloc[-1]#chatGPT helped me with iloc, and the st.colums(5)
col1, col2, col3, col4, col5 = st.columns(5)
with col1: st.metric(label='Latest Unemployment Rates', value = f"{latest['Unemployment Rate']:,.1f}%")#ChatGPT gave me this one as an example so I could do the rest
with col2: st.metric(label = 'Latest Nonfarm Employment Data (thousands)',value =f'{latest['Total Nonfarm Employment']:,.0f}')
with col3:st.metric(label = 'Latest Average Hourly Earnings Data', value = f'${latest['Average Hourly Earnings']:,.2f}')
with col4:st.metric(label='Latest Average Hours Worked Weekly Data',value = f'{latest['Average Weekly Hours Worked']:,.1f}')
with col5:st.metric(label='Latest Weekly Income Data', value = f'${latest['Average Weekly Income']:,.2f}')

#I wanted to add a year dropdown and ChatGPT walked me through how to do it
total_data['year'] = total_data['date'].dt.year
years = sorted(total_data['year'].unique(), reverse = True)
select_year = st.selectbox('Select Year',['All Years'] + years)
if select_year == 'All Years':
  filtered_data=total_data
else:
  filtered_data = total_data [total_data['year'] == select_year]


#Unemployment chart, titled, labeled, and sent to streamlit
chart1 = px.line(filtered_data, x='M-Y', y='Unemployment Rate', title='Unemployment Rate Over Time', labels={'M-Y':'Date', 'Unemployment Rate':'Unemployment Rate (%)'})
stchart1 = st.plotly_chart(chart1)

#Nonfarm employment chart named and sent to streamlit
chart2 = px.line(filtered_data, x=filtered_data['M-Y'], y=filtered_data['Total Nonfarm Employment'], title='Total Nonfarm Employment Over Time', labels={'M-Y':'Date', 'Total Nonfarm Employment':'Total Nonfarm Employment (in thousands)'})
stchart2 = st.plotly_chart(chart2)

# Here I wanted to make a two-axis chart comparing hours weekly to average hourly pay, I got the outline for this code from https://plotly.com/python/multiple-axes/
chart3 = make_subplots(specs=[[{"secondary_y":True}]]) 
#I assign them to secondary or not y axes, give them a x which is the same for both and I rename the variables to look pretty
chart3.add_trace(go.Scatter(x=filtered_data['M-Y'], y = filtered_data['Average Hourly Earnings'], name ='Hourly Earnings'), secondary_y=False,)
chart3.add_trace(go.Scatter(x=filtered_data['M-Y'], y= filtered_data['Average Weekly Hours Worked'], name = 'Weekly Hours'), secondary_y=True,)
chart3.update_layout(title_text='Average Hourly Wage Compared to Average Hours Worked')
chart3.update_xaxes(title_text='Date')
chart3.update_yaxes(title_text='Average Earnings per Hour (Seasonally Adjusted $)' ,secondary_y = False)
chart3.update_yaxes(title_text = 'Average Hours Worked Eaach Week (Seasonally Adjusted)',range=[30,40],ticktext=['30','32','34','36','38','40'],secondary_y=True) #chatGPT helped with the ticktext, tickvals, and range but they did not work
#save it to streamlit
stchart3 = st.plotly_chart(chart3)

#Here is the chart from the data I gathered above, I wanted to see the average weekly income on a graph, if I had inflation stats I could compare them as well
chart4 = px.bar(filtered_data, x ='M-Y' , y='Average Weekly Income', title='Average Weekly Income',range_y=[750,1500],labels={'M-Y':'Date','Average Weekly Income':'Average Weekly Income (Seasonally Adjusted $)'})
tickvals=[750,1000,1250,1500]
stchart4 = st.plotly_chart(chart4,theme='streamlit')

#Create a dataframe of the full data at the end of the page
st.title('Raw Data')
st.dataframe(filtered_data)

#used google to find how to turn a df to a csv so other people can download it
def tocsv(filtered_data):#googled to get this code
  return filtered_data.to_csv(index = False)
csv1 = tocsv(filtered_data)
#ChatGPT was supposed to help me create the download button and did it very wrong so I had to go back and fix it
st.download_button(label = 'Export Data', data = csv1 , file_name = "BLS_Economic_Data.csv")

#citations and notes
st.subheader('Notes')

st.caption("This dashboard was created for a master's student's final project. AI helped debug and write certain code marked in the GitHub. Coding is very difficult but I stand upon this dashboard not broken or defeated but a victor despite the odds. All of the data was gathered using an API from the U.S. Bureau of Labor Statistics.")
st.caption("U.S. Bureau of Labor Statistics (n.d.) Unemployment Rate [LNS1400000], https://data.bls.gov/toppicks?survey=bls ")
st.caption("U.S. Bureau of Labor Statistics (n.d.) All employees, thousdands, total nonfarm, seasonally adjusted [CES0000000001], https://data.bls.gov/toppicks?survey=bls")
st.caption("U.S. Bureau of Labor Statistics. (n.d.) Average weekly hours of all employees, total private, seasonally adjusted [CES0500000002], https://data.bls.gov/toppicks?survey=bls")
st.caption("U.S. Bureau of Labor Statistics. (n.d.) Average hourly earnings of all employees, total private, seasonally adjusted [	CES0500000003], https://data.bls.gov/toppicks?survey=bls")
