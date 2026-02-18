#modules imported
import requests
import pandas as pd
import boto3
import os

#defining s3 variable to support S3 functions
s3=boto3.client('s3')
def lambda_handler(event, context):

#inputs
standings_url="https://api-web.nhle.com/v1/standings/now"
s3_name=os.environ["S3_BUCKET_NAME"]
s3_keyname=os.environ.get("S3_KEY_NAME","nhlstandings/nhl_standings.csv")
#Fetch NHL Standings Data
response = requests.get(standings_url)
if response.status_code == 200:
    standings_data = response.json()
    standings_df=pd.DataFrame(standings_data["standings"])
    #Extracting English Name from JSON
    standings_df['teamName'] = standings_df['teamName'].apply(lambda englishname: englishname.get('default'))
    #defining columns for dataframe
    columns=['teamName',
            'points', 
            'wins', 
            'losses', 
            'otLosses', 
            'gamesPlayed', 
            'goalDifferential', 
            'pointPctg',
            'conferenceName',
            'divisionName',
            'teamLogo'
    ]
    file_path='/tmp/nhl_standings.csv'
    standings_df[columns].to_csv(file_path,index=False)
    #Upload to S3
    s3.upload_file(file_path, s3_name, s3_keyname)
    return {
     'body': f"NHL standings data successfully uploaded to S3 bucket '{s3_name}' with key '{s3_keyname}'."
    }
else:
    print(f"Error fetching standings: {response.status_code}")
