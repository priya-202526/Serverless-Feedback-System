
import json
import boto3
import base64
import os
from datetime import datetime
import uuid
import html

# Configurable variables from environment variables
TABLE_NAME = os.environ.get('TABLE_NAME', 'Feedback-table')
BUCKET_NAME = os.environ.get('BUCKET_NAME', 'feedback-form-pdf')
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'kpriyanka1400@gmail.com')
REGION = os.environ.get('REGION', 'ap-southeast-2')

# Initialize AWS clients
dynamodb = boto3.resource('dynamodb', region_name=REGION)
s3 = boto3.client('s3', region_name=REGION)
ses = boto3.client('ses', region_name=REGION)


def lambda_handler(event, context):

    print("Event received:", json.dumps(event))

    # CORS support for OPTIONS requests
    if event.get('httpMethod') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': '*',
                'Access-Control-Allow-Methods': 'POST,OPTIONS'
            },
            'body': ''
        }

    try:
        # Parse incoming request
        if 'body' in event:
            request_body = event['body']

            if event.get('isBase64Encoded'):
                request_body = base64.b64decode(request_body).decode('utf-8')

            body = json.loads(request_body) if isinstance(request_body, str) else request_body

        elif 'name' in event and 'email' in event:
            body = event

        else:
            return {
                'statusCode': 400,
                'headers': {
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Invalid request format.'
                })
            }

        # Extract feedback details
        feedback_id = str(uuid.uuid4())

        name = body.get('name', '')
        email = body.get('email', '')
        message = body.get('message', '')
        file_base64 = body.get('file_base64')

        if not name or not email or not message:
            return {
                'statusCode': 400,
                'headers': {
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'message': 'Name, email and message are required.'
                })
            }

        file_url = None

        # Upload optional PDF attachment to S3
        if file_base64:
            key = f"{feedback_id}.pdf"

            pdf_data = base64.b64decode(file_base64.split(',')[-1])

            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=key,
                Body=pdf_data,
                ContentType='application/pdf'
            )

            # Generate pre-signed URL (24 hours)
            file_url = s3.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': BUCKET_NAME,
                    'Key': key
                },
                ExpiresIn=86400
            )

        # Store feedback in DynamoDB
        table = dynamodb.Table(TABLE_NAME)

        table.put_item(
            Item={
                'feedback_id': feedback_id,
                'name': name,
                'email': email,
                'message': message,
                'file_url': file_url,
                'timestamp': datetime.utcnow().isoformat()
            }
        )

        # Escape user-provided content before inserting into HTML
        safe_name = html.escape(str(name))
        safe_email = html.escape(str(email))
        safe_message = html.escape(str(message)).replace('\n', '<br>')

        attachment_row = ''

        if file_url:
            attachment_row = f"""
                <tr>
                    <td class="label">Attachment</td>
                    <td>
                        <a href="{html.escape(file_url, quote=True)}"
                           target="_blank"
                           class="image-link">
                           View PDF Attachment
                        </a>
                    </td>
                </tr>
            """

        # Send email notification using SES
        response = ses.send_email(
            Source=ADMIN_EMAIL,
            Destination={
                'ToAddresses': [ADMIN_EMAIL]
            },
            Message={
                'Subject': {
                    'Data': 'New Feedback Received',
                    'Charset': 'UTF-8'
                },
                'Body': {
                    'Html': {
                        'Data': f"""
                        <!DOCTYPE html>
                        <html>
                        <head>
                            <style>
                                body {{
                                    font-family: Arial, sans-serif;
                                    background-color: #f1f5f9;
                                    padding: 40px 0;
                                }}

                                .container {{
                                    max-width: 600px;
                                    margin: auto;
                                    background-color: #ffffff;
                                    border-radius: 10px;
                                    padding: 30px;
                                }}

                                h2 {{
                                    color: #1d4ed8;
                                    border-bottom: 2px solid #e2e8f0;
                                    padding-bottom: 10px;
                                }}

                                table {{
                                    width: 100%;
                                    border-collapse: collapse;
                                }}

                                td {{
                                    padding: 12px 10px;
                                    vertical-align: top;
                                    border-bottom: 1px solid #e2e8f0;
                                }}

                                td.label {{
                                    font-weight: bold;
                                    background-color: #f8fafc;
                                    width: 30%;
                                    color: #475569;
                                }}

                                .message {{
                                    white-space: pre-wrap;
                                }}

                                .image-link {{
                                    color: #2563eb;
                                    font-weight: bold;
                                    text-decoration: none;
                                }}

                                .footer {{
                                    margin-top: 30px;
                                    font-size: 12px;
                                    color: #94a3b8;
                                    text-align: center;
                                }}
                            </style>
                        </head>

                        <body>
                            <div class="container">

                                <h2>New Feedback Received</h2>

                                <table>
                                    <tr>
                                        <td class="label">Name</td>
                                        <td>{safe_name}</td>
                                    </tr>

                                    <tr>
                                        <td class="label">Email</td>
                                        <td>{safe_email}</td>
                                    </tr>

                                    <tr>
                                        <td class="label">Message</td>
                                        <td class="message">{safe_message}</td>
                                    </tr>

                                    {attachment_row}

                                </table>

                                <div class="footer">
                                    This email was automatically sent
                                    from your feedback form.
                                </div>

                            </div>
                        </body>
                        </html>
                        """,
                        'Charset': 'UTF-8'
                    }
                }
            }
        )

        print(f"SES Email sent. Message ID: {response['MessageId']}")

        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': '*',
                'Access-Control-Allow-Methods': 'POST,OPTIONS'
            },
            'body': json.dumps({
                'message': 'Feedback submitted successfully',
                'feedback_id': feedback_id
            })
        }

    except Exception as e:

        print("Error occurred:", str(e))

        return {
            'statusCode': 500,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': '*',
                'Access-Control-Allow-Methods': 'POST,OPTIONS'
            },
            'body': json.dumps({
                'message': 'Internal server error',
                'error': str(e)
            })
        }
