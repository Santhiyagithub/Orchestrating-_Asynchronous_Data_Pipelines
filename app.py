from flask import Flask, request, jsonify
from tasks import process_data_task
from models import init_db
import sqlalchemy.exc

app = Flask(__name__)

# Ensure db tables are created on app startup
try:
    with app.app_context():
        init_db()
except sqlalchemy.exc.OperationalError:
    # DB might not be ready during the very first boot of the web container
    pass

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200

@app.route('/submit-data', methods=['POST'])
def submit_data():
    """
    Accepts web-scraped data (JSON) and offloads processing to Celery.
    Immediate response is given to the client to prevent blocking.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON payload provided"}), 400

    # Offload the task asynchronously
    task = process_data_task.delay(data)
    
    return jsonify({
        "message": "Data received and queued for asynchronous processing.",
        "task_id": task.id
    }), 202

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
