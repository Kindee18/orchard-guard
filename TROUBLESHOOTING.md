# Troubleshooting & Engineering Decisions: Orchard-Guard

This document outlines the real-world technical challenges encountered during the development and testing of Orchard-Guard and the solutions implemented to resolve them.

## 1. LocalStack CLI Dependency Conflict
### Problem
The local `localstack` CLI failed to initialize with a `TypeError: Parameter.__init__() got an unexpected keyword argument 'deprecated'`. This was due to a version mismatch between the installed LocalStack CLI and its dependencies (specifically `click`).

### Solution
Bypassed the local CLI tool by using **Docker Compose** to run the official LocalStack container directly. This ensured a stable, isolated environment for AWS service emulation without relying on host-level Python dependencies.

---

## 2. DynamoDB Float vs. Decimal Mismatch
### Problem
During initial simulation runs, the Lambda function crashed with:
`TypeError: Float types are not supported. Use Decimal types instead.`
This occurred because the `boto3` DynamoDB resource requires `decimal.Decimal` types for numeric values, but the incoming JSON transaction data was parsed as Python `floats`.

### Solution
Implemented a recursive `float_to_decimal` utility function within the Lambda handler. This function traverses the transaction payload and converts all float values to strings and then to `Decimal` objects, ensuring compatibility with DynamoDB's strict typing.

---

## 3. Asynchronous Race Conditions in Verification
### Problem
The initial verification script reported `NOT FOUND` for processed transactions. This was caused by two issues:
1. **Processing Delay:** The script was querying DynamoDB immediately after ingestion, before the Lambda had finished processing.
2. **State Transition:** The script was specifically looking for records with a `Timestamp` of `PENDING`. However, the Lambda logic is designed to delete the `PENDING` record once a match is found and replace it with a final `COMPLETED` record with a unique timestamp.

### Solution
- Added a 10-second wait period in the simulation script to allow for Kinesis-to-Lambda trigger latency.
- Updated the verification logic to query DynamoDB using only the `CorrelationID` (Partition Key), allowing it to find the final record regardless of the unique sort key (Timestamp).

---

## 4. Terraform Deployment Synchronization
### Problem
Terraform did not always detect changes to the Lambda function's `.zip` payload if the filename remained the same, leading to "No changes" reports even after the code was fixed.

### Solution
Used `awslocal lambda update-function-code` to manually force-push the updated ZIP during the testing phase. For production-grade CI/CD, I recommend using the `source_code_hash` attribute in Terraform with `filebase64sha256()` to ensure every code change triggers a redeployment.
