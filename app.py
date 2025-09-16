import json
import os
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__)

CONFIG_FILE = 'config.json'

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/model', methods=['GET'])
def get_model():
    try:
        with open(CONFIG_FILE, 'r') as f:
            data = json.load(f)
            return jsonify(data)
    except FileNotFoundError:
        return jsonify({"error": "Config file not found"}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON in config file"}), 500

@app.route('/api/model', methods=['POST'])
def update_model():
    data = request.get_json()
    if not data or 'model' not in data:
        return jsonify({"error": "Invalid request body"}), 400

    new_model = data['model']

    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump({"model": new_model}, f, indent=2)
        return jsonify({"success": True, "model": new_model})
    except IOError:
        return jsonify({"error": "Could not write to config file"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
