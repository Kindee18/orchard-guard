# Orchard-Guard: Real-Time Legacy-to-Cloud Drift Detection

## Purpose
Orchard-Guard is a specialized observability tool designed for Mechanical Orchard's "Steel Thread" modernization strategy. During the incremental migration of legacy mainframe logic to modern cloud-native environments, it is critical to ensure functional parity between the two systems. Orchard-Guard provides real-time detection of behavioral "drifts" by comparing the outputs of legacy and cloud components for every transaction.

## Problem Solved
When modernizing legacy systems, standard unit tests often fail to capture edge cases in production data. Orchard-Guard solves this by:
1. **Ensuring Parity:** Validating that the new cloud logic produces the exact same results as the legacy system.
2. **Reducing Risk:** Identifying regressions or logic errors immediately before a full cutover.
3. **Automated Alerting:** Notifying engineers of functional drifts via SNS alerts.

## Architecture
- **Kinesis Data Stream:** Acts as the ingestion layer for both legacy and cloud transaction records.
- **AWS Lambda (Comparator):** Processes the stream, buffers records in DynamoDB, and performs the functional comparison.
- **DynamoDB (State Store):** Stores pending and completed transaction records, ensuring matching even if records arrive out of order.
- **SNS (Alerting):** Sends real-time alerts when a functional drift is detected.
- **Terraform (IaC):** Manages all infrastructure components.

## Setup & Testing
### Prerequisites
- Docker & Docker Compose
- Terraform
- Python 3.10+

### Deployment
1. Start the local environment:
   ```bash
   cd orchard-guard
   docker-compose up -d
   ```
2. Deploy infrastructure:
   ```bash
   cd terraform
   terraform init
   terraform apply -auto-approve
   ```

### Running Simulation
The simulation generates synthetic transactions from both "Legacy" and "Cloud" sources and verifies that Orchard-Guard correctly identifies drifts (e.g., mismatched fees or statuses).
```bash
export PYTHONPATH=$PYTHONPATH:$(pwd)
python3 scripts/run_simulation.py
```

## How this helps Mechanical Orchard
Mechanical Orchard specializes in de-risking modernization. By implementing Orchard-Guard, they can provide clients with an "Auditable Parity" guarantee, showing empirical proof that the cloud-native system behaves identically to the legacy mainframe for millions of transactions before decommissioning the old hardware.
