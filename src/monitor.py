import psutil
import torch
import GPUtil
from datetime import datetime

def get_metrics():
    """
    Returns a dictionary of system metrics: CPU, RAM, Disk, GPU (if available).
    """
    metrics = {
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # CPU
    metrics['cpu_percent'] = psutil.cpu_percent(interval=0.1)
    metrics['cpu_count'] = psutil.cpu_count()

    # RAM
    virtual_mem = psutil.virtual_memory()
    metrics['ram_total_gb'] = round(virtual_mem.total / (1024 ** 3), 2)
    metrics['ram_used_gb'] = round(virtual_mem.used / (1024 ** 3), 2)
    metrics['ram_percent'] = virtual_mem.percent

    # Disk (root partition)
    disk_usage = psutil.disk_usage('/')
    metrics['disk_total_gb'] = round(disk_usage.total / (1024 ** 3), 2)
    metrics['disk_used_gb'] = round(disk_usage.used / (1024 ** 3), 2)
    metrics['disk_percent'] = disk_usage.percent

    # GPU
    if torch.cuda.is_available():
        gpus = GPUtil.getGPUs()
        if gpus:
            gpu = gpus[0]  # Assume single GPU; extend for multi if needed
            metrics['gpu_name'] = gpu.name
            metrics['gpu_util_percent'] = gpu.load * 100
            metrics['gpu_memory_total_gb'] = round(gpu.memoryTotal / 1024, 2)
            metrics['gpu_memory_used_gb'] = round(gpu.memoryUsed / 1024, 2)
            metrics['gpu_memory_percent'] = (gpu.memoryUsed / gpu.memoryTotal) * 100
        else:
            metrics['gpu'] = "GPU detected but no details available"
    else:
        metrics['gpu'] = "No GPU available"

    return metrics

def print_metrics(prefix=""):
    metrics = get_metrics()
    print(f"{prefix} Metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")
    print("\n")