import json
import boto3
from botocore.exceptions import ClientError
import logging
import time

# Initialize DynamoDB and SNS clients
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')
table = dynamodb.Table('Users')  
sns_topic_arn = 'arn:aws:sns:us-east-1:891376984088:UserSignupNotifications'  

def lambda_handler(event, context):
    # Parse request body
    
    username = event.get('username')
    password = event.get('password')  
    email = event.get('email')
    first_name = event.get('first_name')
    last_name = event.get('last_name')
    
    try:
        
        response = table.put_item(
            Item={
                'username': username,
                'password': password,  
                'email': email,
                'first_name': first_name,
                'last_name': last_name
            },
            ConditionExpression='attribute_not_exists(username)'
        )
        
         
        subscribe_response = sns.subscribe(
            TopicArn=sns_topic_arn,
            Protocol='email',
            Endpoint=email  
        )
        
        time.sleep(15)
        
        # Send SNS notification
        sns_response = sns.publish(
            TopicArn=sns_topic_arn,
            Message=f'Welcome {first_name} {last_name}! Thank you for signing up.',
            Subject='Signup Successful',
            MessageAttributes={
                'email': {
                    'DataType': 'String',
                    'StringValue': email
                }
            }
        )
        
        return {
            'statusCode': 200,
            'message': 'Signup successful'
        }
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return {
                'statusCode': 400,
                'message': 'User already exists'
            }
        else:
            logging.error(f"Unexpected error: {e}")
            return {
                'statusCode': 500,
                'message': 'Internal server error'
            }
    except Exception as e:
        logging.error(f"General error: {e}")
        return {
            'statusCode': 500,
            'message': 'Internal server error'
        }
