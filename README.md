# Docker Load Balancer Project

This project is a website that runs on three servers at the same time. It demonstrates how to build a strong application that doesn't crash easily.

It uses Docker to create a team of containers that work together: a "Traffic Cop" to direct users, three "Workers" to handle the clicks, and a "Database" to remember the score.

## How it Works

1.  **The Traffic Cop (Nginx):** When you open the website, you talk to this container first. It automatically passes you to one of the three worker containers so no single server gets overwhelmed.
2.  **The Workers (Python App):** These are three copies of the same application. They handle your clicks and send the numbers to the database.
3.  **The Database (Redis):** This is the shared memory. All three workers save the click counts here. This ensures that even if you switch servers, the total count is always correct.

## Cool Things It Does

* **Traffic Distribution:** You can refresh the page and see that different servers (Container IDs) are serving you.
* **Data Safety:** You can stop or restart the containers, and the click count will not be lost because it is saved in a database file.
* **Team Leader:** Every 10 seconds, the three workers "vote" to pick a leader. That leader writes a summary of the total clicks to a log file.
* **Activity Logs:** The project creates a text file on your computer (`traffic.txt`) that shows exactly which server handled which click and when.

## What You Need

* Docker installed on your computer.

## How to Run

1.  **Download the code:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/docker-load-balancer.git](https://github.com/YOUR_USERNAME/docker-load-balancer.git)
    cd docker-load-balancer
    ```

2.  **Start the project:**
    This command tells Docker to build the app and start 3 copies of the worker.
    ```bash
    docker-compose up --build --scale web-app=3
    ```

3.  **Open the website:**
    Go to `http://localhost:8080` in your browser.

4.  **See the proof:**
    Open the `project_logs` folder in your project files to see the `traffic.txt` log growing in real-time.

## Files in this Project

* `app.py`: The Python code that runs the website and the background leader task.
* `nginx.conf`: The instructions for the "Traffic Cop" on how to route users.
* `docker-compose.yml`: The master plan that tells Docker how to run all the containers together.
* `Dockerfile`: The recipe for building the Python app.
