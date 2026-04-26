import time
import uuid
import random
import boto3
from src.simulators.legacy_simulator import simulate_legacy_transaction
from src.simulators.cloud_simulator import simulate_cloud_transaction

# LocalStack configuration for verification
dynamodb = boto3.resource('dynamodb', 
                         endpoint_url='http://localhost:4566',
                         region_name='us-east-1',
                         aws_access_key_id='test',
                         aws_secret_access_key='test')

TABLE_NAME = 'orchard-drifts'

def run_test_suite(iterations=5):
    table = dynamodb.Table(TABLE_NAME)
    print(f"--- Starting Orchard-Guard Simulation ({iterations} iterations) ---")
    
    test_ids = []
    
    for i in range(iterations):
        correlation_id = str(uuid.uuid4())
        amount = round(random.uniform(100.0, 500.0), 2)
        # Induce drift on every 3rd transaction
        should_drift = (i % 3 == 0)
        
        print(f"\nIteration {i+1}: ID {correlation_id}")
        
        # Simulate Legacy system processing
        simulate_legacy_transaction(correlation_id, amount)
        
        # Simulate Cloud system processing (slightly delayed)
        time.sleep(1)
        simulate_cloud_transaction(correlation_id, amount, should_drift=should_drift)
        
        test_ids.append(correlation_id)
        time.sleep(2)

    print("\n--- Waiting for Lambda processing (10s) ---")
    time.sleep(10)
    
    print("\n--- Verification Results ---")
    for cid in test_ids:
        # Query by partition key only to find the completed record
        from boto3.dynamodb.conditions import Key
        res = table.query(KeyConditionExpression=Key('CorrelationID').eq(cid))
        
        items = res.get('Items', [])
        if items:
            for item in items:
                # Filter out any lingering PENDING items if they exist
                if item.get('Timestamp') == 'PENDING':
                    continue
                status = item.get('Status', 'UNKNOWN')
                drift = item.get('DriftDetected', False)
                print(f"ID: {cid} | Status: {status} | Drift: {drift}")
        else:
            print(f"ID: {cid} | Result: NOT FOUND (Processing delay?)")

if __name__ == "__main__":
    run_test_suite()
