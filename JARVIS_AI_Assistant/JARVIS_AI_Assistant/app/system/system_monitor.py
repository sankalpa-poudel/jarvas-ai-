import platform
import psutil
import shutil

def snapshot():
    cpu = psutil.cpu_percent(interval=0.15)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\" if platform.system() == "Windows" else "/")
    battery = psutil.sensors_battery()
    return {
        "cpu": cpu,
        "ram": memory.percent,
        "storage": disk.percent,
        "battery": None if battery is None else battery.percent,
        "os": f"{platform.system()} {platform.release()}",
        "uptime": int(__import__("time").time() - psutil.boot_time()),
        "total_ram_gb": round(memory.total / (1024**3), 1),
        "free_disk_gb": round(disk.free / (1024**3), 1),
    }
