import json
import boto3
from boto3.dynamodb.conditions import Key

# Initialize a DynamoDB client
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('Users')  

def lambda_handler(event, context):

    username = event.get('username')
    password = event.get('password')
    
    if not username or not password:
        # Missing username or password in the request
        return {
            'statusCode': 400,
            'message': 'Missing username or password'
        }
    
    
    response = table.query(
        KeyConditionExpression=Key('username').eq(username)
    )
    
    if 'Items' in response and len(response['Items']) > 0:
        user = response['Items'][0]  
        stored_password = user.get('password')
        
        
        if password == stored_password:
            return {
                'statusCode': 200,
                'message': 'Login successful'
            }
        else:
            return {
                'statusCode': 401,
                'message': 'Login failed'
            }
    else:
        
        return {
            'statusCode': 404,
            'message': 'User not found'
        }
