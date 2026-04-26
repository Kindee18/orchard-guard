import json
import base64
import boto3
import os
from datetime import datetime
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

TABLE_NAME = os.environ.get('DRIFTS_TABLE', 'orchard-drifts')
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')

def float_to_decimal(obj):
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, dict):
        return {k: float_to_decimal(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [float_to_decimal(i) for i in obj]
    return obj

def lambda_handler(event, context):
    table = dynamodb.Table(TABLE_NAME)
    
    for record in event['Records']:
        # Kinesis data is base64 encoded
        payload = base64.b64decode(record['kinesis']['data']).decode('utf-8')
        data = json.loads(payload)
        
        correlation_id = data.get('CorrelationID')
        source = data.get('Source') # 'legacy' or 'cloud'
        output = float_to_decimal(data.get('Output'))
        timestamp = datetime.utcnow().isoformat()
        
        if not correlation_id:
            continue
            
        # Check if the other source has already sent its data
        response = table.get_item(Key={'CorrelationID': correlation_id, 'Timestamp': 'PENDING'})
        
        if 'Item' in response:
            stored_item = response['Item']
            stored_source = stored_item['Source']
            stored_output = stored_item['Output']
            
            if stored_source != source:
                # We have both! Compare them.
                is_drift = (stored_output != output)
                
                # Update record to final state
                table.put_item(Item={
                    'CorrelationID': correlation_id,
                    'Timestamp': timestamp,
                    'LegacyOutput': stored_output if stored_source == 'legacy' else output,
                    'CloudOutput': output if source == 'cloud' else stored_output,
                    'DriftDetected': is_drift,
                    'Status': 'COMPLETED'
                })
                
                # Delete the PENDING item
                table.delete_item(Key={'CorrelationID': correlation_id, 'Timestamp': 'PENDING'})
                
                if is_drift:
                    print(f"DRIFT DETECTED for {correlation_id}!")
                    if SNS_TOPIC_ARN:
                        sns.publish(
                            TopicArn=SNS_TOPIC_ARN,
                            Message=f"Functional Drift detected for ID {correlation_id}. Legacy: {stored_output}, Cloud: {output}",
                            Subject="ORCHARD-GUARD ALERT: Drift Detected"
                        )
            else:
                # Same source sent twice? Should not happen in this logic, but handle it
                pass
        else:
            # First one to arrive. Store as pending.
            table.put_item(Item={
                'CorrelationID': correlation_id,
                'Timestamp': 'PENDING',
                'Source': source,
                'Output': output,
                'InitialTimestamp': timestamp
            })
            
    return {
        'statusCode': 200,
        'body': json.dumps('Processed records successfully')
    }
