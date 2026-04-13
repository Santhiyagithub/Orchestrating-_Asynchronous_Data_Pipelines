# Orchestrating Asynchronous Data Pipelines

This project demonstrates a scalable, non-blocking architecture using Flask, Celery, and RabbitMQ. Included is a functional backend and an interactive web dashboard for visualizing synchronous vs asynchronous pipeline throughput.

## Project Structure
- `app.py`: Flask application.
- `tasks.py`: Celery tasks for asynchronous processing.
- `simulate_pipeline.py`: Python script simulating the pipeline overhead and saving benchmark results.
- `docker-compose.yml`: Docker services for RabbitMQ, Postgres, etc.

## Outputs & Results

### Output 1: Simulation Script CLI Output
This output from `simulate_pipeline.py` compares the API latency and throughput when simulating traffic through the synchronous versus asynchronous pipelines.

```text
Running Synchronous Pipeline Simulation...
Running Asynchronous Pipeline Simulation (with 4 workers)...

========================================
RESULTS COMPARISON
========================================
Sync API latency:  ~57.78 ms
Async API latency: ~0.075 ms
Sync Throughput:   17.3 records/sec
Async Throughput:  33.6 records/sec
========================================
```

### Image 1: Pipeline Analysis Results
The charts below visualize the system performance, queue length over time, cumulative tasks processed, and response time distributions.

![Image 1: Pipeline Analysis Results](pipeline_results.png)
