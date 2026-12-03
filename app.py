from flask import Flask, request

app = Flask(__name__)

@app.route('/')
def index():
    return '<h1>App Vulnerable DevSecOps</h1><a href="/hello?name=TEST">Probar saludo</a>'

@app.route('/hello')
def hello():
    name = request.args.get('name')
    return f"Hello, {name}!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)