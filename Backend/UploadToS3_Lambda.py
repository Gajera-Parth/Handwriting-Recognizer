import boto3
 
def lambda_handler(event, context):

    s3_client = boto3.client('s3')
    textract_client = boto3.client('textract')

    bucket_name = event['Records'][0]['s3']['bucket']['name']

    object_key = event['Records'][0]['s3']['object']['key']

    response = s3_client.get_object(Bucket=bucket_name, Key=object_key)

    textract_response = textract_client.detect_document_text(

        Document={

            'S3Object': {

                'Bucket': bucket_name,

                'Name': object_key

            }

        }

    )

    detected_text = ''

    for item in textract_response['Blocks']:

        if item['BlockType'] == 'LINE':

            detected_text += item['Text'] + '\n'

    return {

        'statusCode': 200,

        'body': detected_text

    }
