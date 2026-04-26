import boto3
import json
import time
import random

# LocalStack configuration
kinesis = boto3.client('kinesis', 
                       endpoint_url='http://localhost:4566',
                       region_name='us-east-1',
                       aws_access_key_id='test',
                       aws_secret_access_key='test')

STREAM_NAME = 'orchard-data-stream'

def simulate_cloud_transaction(correlation_id, amount, should_drift=False):
    # If drifting, slightly change the fee calculation
    fee_rate = 0.021 if should_drift else 0.02
    
    payload = {
        'CorrelationID': correlation_id,
        'Source': 'cloud',
        'Output': {
            'status': 'APPROVED',
            'amount': amount,
            'fee': round(amount * fee_rate, 2)
        },
        'Timestamp': time.time()
    }
    
    print(f"Cloud sending: {correlation_id} (Drift: {should_drift})")
    kinesis.put_record(
        StreamName=STREAM_NAME,
        Data=json.dumps(payload),
        PartitionKey=correlation_id
    )

# Note: This simulator will be called by a main script to match IDs from the legacy simulator
