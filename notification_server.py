from flask import Flask, jsonify, request
import base64
from rich.console import Console
from rich.table import Table
import xml.etree.ElementTree as ET
import base64
import tempfile
import subprocess
import os
import sys
import json
from datetime import datetime


app = Flask(__name__)

@app.route('/')
def home():
    return '''
    <h1>Welcome to Flask Server</h1>
    <p>Try these endpoints:</p>
    <ul>
        <li><a href="/">Home</a></li>
        <li><a href="/hello">Hello</a></li>
        <li><a href="/api/data">API Data</a></li>
        <li><a href="/users">Users</a></li>
    </ul>
    '''

@app.route('/hello')
def hello():
    return '<h1>Hello World!</h1>'

@app.route('/api/data')
def get_data():
    return jsonify({
        'name': 'Python Server',
        'version': '1.0',
        'status': 'running'
    })

@app.route('/users', methods=['GET', 'POST'])
def users():
    if request.method == 'POST':
        data = request.get_json()
        return jsonify({'message': 'User created', 'data': data})
    
    return jsonify({'users': ['Alice', 'Bob', 'Charlie']})

@app.route('/user/<username>')
def show_user(username):
    return f'<h1>User Profile: {username}</h1>'

@app.route('/start-notification', methods=['GET','POST'])
def start_notification():
    if request.method=='POST':
        data=request.get_json()
        print(f'started data-------------> {data} ')
        return jsonify({'message':'started', 'data':data})
    return jsonify({'message':'working for get'})


@app.route('/end-notification', methods=['GET','POST'])
def end_notification():
    if request.method=='POST':
        data=request.get_json()
        #print(f'end notification data ---------------> {data}')
        # Encode to base64
        decoded_bytes = base64.b64decode(data['coverage']['rawData'])
        xml_string = decoded_bytes.decode('utf-8')
        #print(f'{xml_string}')
        coverage_data=json.loads(xml_string)

        # Parse and display coverage
        print("\n" + "="*100)
        print(f"{'File':<40} | {'% Stmts':>8} | {'% Branch':>10} | {'% Funcs':>8} | {'% Lines':>8} | {'Uncovered Lines':<20}")
        print("-"*100)

        print(f'final output------>')
        for file_path, file_data in coverage_data.items():
            # Extract coverage metrics
            statements = file_data.get('s', {})
            branches = file_data.get('b', {})
            functions = file_data.get('f', {})
            
            # Calculate percentages
            stmt_total = len(statements)
            stmt_covered = sum(1 for v in statements.values() if v > 0)
            stmt_pct = (stmt_covered / stmt_total * 100) if stmt_total > 0 else 100
            
            # Shorten file path
            short_path = file_path.split('/')[-1] if '/' in file_path else file_path
            if len(short_path) > 37:
                short_path = '...' + short_path[-34:]
            
            # Find uncovered lines
            uncovered = [str(k) for k, v in file_data.get('statementMap', {}).items() 
                        if statements.get(str(k), 0) == 0]
            uncovered_str = ','.join(uncovered[:5]) if uncovered else ''
            
            print(f"{short_path:<40} | {stmt_pct:>7.2f} | {stmt_pct:>9.2f} | {stmt_pct:>7.2f} | {stmt_pct:>7.2f} | {uncovered_str:<20}")
        
        print("="*100 + "\n")
        # Save to temp file and display with bat
        #with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
        #    f.write(xml_string)
        #    tmp_file = f.name
        #try:
         #   subprocess.run(['bat', tmp_file])
        #except:
          #  with open(tmp_file) as f:
         #       print(f.read())
        #finally:
         #   os.unlink(tmp_file)
        return jsonify({'message':'decoded successfully','data':xml_string})
    return jsonify({'message':'end notification working for get '})

@app.route('/build-completed', methods=['GET','POST'])
def build_completed():
    if request.method=='POST':
        
        # Get raw request data
        raw_data = request.get_data()
        # Get parsed data
        json_data = request.get_json() if request.is_json else None
        form_data = request.form
        print(json_data)
        current_time=datetime.now()
        output_file_name=f"results_{json_data['notificationId']}.json"
        with open(output_file_name, 'w') as f:
            json.dump(json_data, f, indent=2)
        return  jsonify({'message':'received'}), 200



if __name__ == '__main__':
    app.run(debug=True, port=5000)
