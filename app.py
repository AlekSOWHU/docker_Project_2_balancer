from flask import Flask, render_template, request, jsonify
import redis
import socket
import datetime
import os
import threading
import time

app = Flask(__name__)
cache = redis.Redis(host='redis-db', port=6379)
LOG_FILE = "/app/logs/traffic.txt"
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# --- PART 1: THE LEADER (Background Task) ---
def monitor_database():
    container_id = socket.gethostname()
    time.sleep(5) 

    while True:
        try:
            # 1. Try to become the Leader (The "Talking Stick")
            # We set a lock that expires in 8 seconds. 
            # Only ONE container will succeed at this.
            is_leader = cache.set("log_leader", container_id, nx=True, ex=8)

            if is_leader:
                # 2. Calculate Grand Total
                total = 0
                all_keys = cache.keys('*') 
                for key in all_keys:
                    k = key.decode()
                    # Don't count internal system keys
                    if k == "log_leader" or k == "last_reported_total": continue
                    
                    val = cache.get(key)
                    if val: total += int(val)

                # 3. Check if total changed since last report
                last_reported = cache.get("last_reported_total")
                if last_reported:
                    last_reported = int(last_reported)
                else:
                    last_reported = -1

                if total != last_reported:
                    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
                    # Special "Leader" Icon 👑
                    message = f"[{timestamp}] 👑 LEADER REPORT ({container_id}): Grand Total is now {total}\n"
                    
                    with open(LOG_FILE, "a") as f:
                        f.write(message)
                    print(message, flush=True)
                    
                    # Update memory so we don't spam the same number
                    cache.set("last_reported_total", total)

        except Exception as e:
            print(f"Monitor Error: {e}", flush=True)

        time.sleep(10)

# Start the background thread
threading.Thread(target=monitor_database, daemon=True).start()

# --- PART 2: THE WORKER (Instant Response) ---
@app.route('/')
def index():
    return render_template('index.html', hostname=socket.gethostname())

@app.route('/click', methods=['POST'])
def click():
    data = request.json
    color = data.get('color', 'unknown')
    container_id = socket.gethostname()
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    
    # 1. Update Database
    count = cache.incr(color)
    
    # 2. Write SPECIFIC Log Entry Immediately
    # Standard "Worker" Icon 🔨
    log_entry = f"[{timestamp}] 🔨 WORKER LOG   ({container_id}): Handled {color}  click | Total {color}: {count}\n"
    
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)
        
    print(log_entry, flush=True)
    return jsonify({"status": "success", "color": color, "count": count})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)