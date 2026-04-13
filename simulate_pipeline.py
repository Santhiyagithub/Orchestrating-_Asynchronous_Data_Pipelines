import time
import queue
import threading
import matplotlib.pyplot as plt
import numpy as np

# Simulation properties
N_REQUESTS = 100
PROCESS_TIME = 0.05  # 50ms processing time for a task (db write etc)
ARRIVAL_RATE = 50    # 50 requests per second

def simulate_sync():
    """Simulates a synchronous API where the thread blocks during processing."""
    response_times = []
    cumulative_time = []
    start_total = time.time()
    
    print("Running Synchronous Pipeline Simulation...")
    for i in range(N_REQUESTS):
        req_start = time.time()
        # Simulate blocking wait
        time.sleep(PROCESS_TIME)
        req_end = time.time()
        
        rt = (req_end - req_start) * 1000 # convert to ms
        response_times.append((i, rt))
        cumulative_time.append((req_end - start_total))
        
    total_time = time.time() - start_total
    throughput = N_REQUESTS / total_time
    return [r[1] for r in response_times], cumulative_time, throughput, total_time

def simulate_async():
    """Simulates an asynchronous API with a queue and worker threads."""
    response_times = []
    cumulative_time = []
    q = queue.Queue()
    queue_lengths = []
    tasks_processed_count = [0]
    tasks_time_tracker = []
    
    start_total = time.time()
    
    # Worker thread simulation
    def worker():
        while True:
            try:
                task = q.get(timeout=0.5)
                time.sleep(PROCESS_TIME) # process time
                tasks_processed_count[0] += 1
                tasks_time_tracker.append((time.time() - start_total, tasks_processed_count[0]))
                q.task_done()
            except queue.Empty:
                break

    print("Running Asynchronous Pipeline Simulation (with 4 workers)...")
    workers = []
    for _ in range(4):
        t = threading.Thread(target=worker)
        t.start()
        workers.append(t)
        
    for i in range(N_REQUESTS):
        req_start = time.time()
        # Put task in queue (nearly instantaneous)
        q.put(f"task_{i}")
        req_end = time.time()
        
        rt = (req_end - req_start) * 1000 # convert to ms
        response_times.append(rt)
        queue_lengths.append(q.qsize())
        
        # Simulate incoming burst of requests
        time.sleep(1 / ARRIVAL_RATE)
        
    q.join() # wait for queue to be fully processed
    total_time = time.time() - start_total
    
    for t in workers:
        t.join()
        
    throughput = N_REQUESTS / total_time
    return response_times, queue_lengths, tasks_time_tracker, throughput, total_time

def plot_results(sync_rt, async_rt, queue_len, async_progress, sync_progress, sync_tp, async_tp):
    fig, axs = plt.subplots(3, 2, figsize=(14, 12))
    fig.suptitle("Orchestrating Asynchronous Data Pipelines - Case Study Results", fontsize=16)
    
    # 1. Wait Time per Request (Line graph)
    axs[0, 0].plot(sync_rt, label="Sync API (Blocking)", color='red')
    axs[0, 0].plot(async_rt, label="Async API (Non-Blocking)", color='blue')
    axs[0, 0].set_title("1. API Response Time per Request")
    axs[0, 0].set_ylabel("Response Time (ms)")
    axs[0, 0].set_xlabel("Request Sequence ID")
    axs[0, 0].legend()
    axs[0, 0].grid(True, linestyle='--', alpha=0.6)
    
    # 2. Queue Length (Async mode only)
    axs[0, 1].plot(queue_len, color='orange', linewidth=2)
    axs[0, 1].set_title("2. RabbitMQ/Celery Queue Length Over Time")
    axs[0, 1].set_ylabel("Pending Tasks in Queue")
    axs[0, 1].set_xlabel("Request Sequence ID")
    axs[0, 1].fill_between(range(len(queue_len)), queue_len, color='orange', alpha=0.3)
    axs[0, 1].grid(True, linestyle='--', alpha=0.6)
    
    # 3. Throughput Bar Chart
    labels = ['Synchronous', 'Asynchronous']
    throughputs = [sync_tp, async_tp]
    bars = axs[1, 0].bar(labels, throughputs, color=['red', 'blue'])
    axs[1, 0].set_title("3. System Throughput Comparison")
    axs[1, 0].set_ylabel("Records Processed / Second")
    for bar in bars:
        height = bar.get_height()
        axs[1, 0].annotate(f'{height:.1f}', xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3), textcoords="offset points", ha='center', va='bottom')
                           
    # 4. Latency Bar Chart (Average Response)
    avg_sync = np.mean(sync_rt)
    avg_async = np.mean(async_rt)
    bars2 = axs[1, 1].bar(labels, [avg_sync, avg_async], color=['red', 'blue'])
    axs[1, 1].set_title("4. Average Main API Blocking Duration")
    axs[1, 1].set_ylabel("Time Blocked (ms)")
    for bar in bars2:
        height = bar.get_height()
        axs[1, 1].annotate(f'{height:.2f}', xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3), textcoords="offset points", ha='center', va='bottom')
                           
    # 5. Cumulative Progress
    sync_x = sync_progress
    sync_y = range(1, len(sync_progress) + 1)
    
    async_x = [p[0] for p in async_progress]
    async_y = [p[1] for p in async_progress]
    
    axs[2, 0].plot(sync_x, sync_y, label="Sync Progress", color='red')
    axs[2, 0].plot(async_x, async_y, label="Async Progress", color='blue')
    axs[2, 0].set_title("5. Cumulative Tasks Processed over Time")
    axs[2, 0].set_ylabel("Tasks Completed")
    axs[2, 0].set_xlabel("Elapsed Time (s)")
    axs[2, 0].legend()
    axs[2, 0].grid(True, linestyle='--', alpha=0.6)
    
    # 6. Response Time Distribution
    axs[2, 1].hist(sync_rt, bins=10, alpha=0.5, label='Sync', color='red')
    axs[2, 1].hist(async_rt, bins=10, alpha=0.5, label='Async', color='blue')
    axs[2, 1].set_title("6. API Response Time Distribution")
    axs[2, 1].set_ylabel("Frequency")
    axs[2, 1].set_xlabel("Response Time (ms)")
    axs[2, 1].legend()
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.savefig('pipeline_results.png')
    print("✅ Generated and saved 6 charts to 'pipeline_results.png'")

if __name__ == "__main__":
    sync_rt, sync_progress, sync_tp, sync_total = simulate_sync()
    async_rt, queue_len, async_progress, async_tp, async_total = simulate_async()
    
    print("\n" + "="*40)
    print("RESULTS COMPARISON")
    print("="*40)
    print(f"Sync API latency:  ~{np.mean(sync_rt):.2f} ms")
    print(f"Async API latency: ~{np.mean(async_rt):.3f} ms")
    print(f"Sync Throughput:   {sync_tp:.1f} records/sec")
    print(f"Async Throughput:  {async_tp:.1f} records/sec")
    print("="*40 + "\n")
    
    plot_results(sync_rt, async_rt, queue_len, async_progress, sync_progress, sync_tp, async_tp)
