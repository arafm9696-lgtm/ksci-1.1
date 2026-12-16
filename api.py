from flask import Flask, request, Response
import subprocess, json, re

app = Flask(__name__)
MY_SECRET_KEY = "TASDIDUL-RED-2026-SECRET"

@app.after_request
def cors(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response

def bangla_json(data):
    return Response(json.dumps(data, ensure_ascii=False), content_type='application/json; charset=utf-8')

@app.route('/')
def home():
    return bangla_json({"status": "Private API - Key Lagbe", "model": "stories15M.bin"})

@app.route('/chat')
def chat():
    key = request.args.get('key', '')
    if key != MY_SECRET_KEY:
        return bangla_json({"error": "ভুল Key! অনুমতি নাই।"})
    q = request.args.get('q', '')
    if not q:
        return bangla_json({"error": "q dao"})
    # C মডেলটা চালাও
    try:
        out = subprocess.run(
            ["./run", "stories15M.bin", "-i", q, "-n", "200", "-t", "0.8"],
            cwd="/data/data/com.termux/files/home/llama",
            capture_output=True, text=True, timeout=60
        )
        text = out.stdout + out.stderr
        # achieved tok/s লাইনটা বাদ দাও
        text = re.sub(r"achieved tok/s:.*", "", text).strip()
        # prompt টা বাদ দিয়া শুধু গল্পটা নাও
        if text.startswith(q):
            text = text[len(q):].strip()
        reply = text if text else "গল্প বানাইতে পারি নাই, আবার চেষ্টা করো।"
    except Exception as e:
        reply = f"Error: {e}"
    return bangla_json({"you": q, "tasdidul_ai": str(reply)})

app.run(host='0.0.0.0', port=5000)
