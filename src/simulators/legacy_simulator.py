import boto3
import json
import time
import random
import uuid

# LocalStack configuration
kinesis = boto3.client('kinesis', 
                       endpoint_url='http://localhost:4566',
                       region_name='us-east-1',
                       aws_access_key_id='test',
                       aws_secret_access_key='test')

STREAM_NAME = 'orchard-data-stream'

def simulate_legacy_transaction(correlation_id, amount):
    payload = {
        'CorrelationID': correlation_id,
        'Source': 'legacy',
        'Output': {
            'status': 'APPROVED',
            'amount': amount,
            'fee': round(amount * 0.02, 2)
        },
        'Timestamp': time.time()
    }
    
    print(f"Legacy sending: {correlation_id}")
    kinesis.put_record(
        StreamName=STREAM_NAME,
        Data=json.dumps(payload),
        PartitionKey=correlation_id
    )

if __name__ == "__main__":
    while True:
        cid = str(uuid.uuid4())
        amt = round(random.uniform(10.0, 1000.0), 2)
        simulate_legacy_transaction(cid, amt)
        time.sleep(2)
