import atexit, threading
from flask import Flask, jsonify, render_template, request, abort
from healer import Healer

app = Flask(__name__)
healer = Healer()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/status")
def status():
    return jsonify(healer.status())

@app.route("/api/kill/<name>", methods=["POST"])
def kill(name):
    # The custom header stops other websites from triggering a kill.
    if request.headers.get("X-Demo") != "1":
        abort(403)
    if not healer.kill(name):
        abort(404)
    return jsonify(ok=True)

if __name__ == "__main__":
    healer.launch()
    atexit.register(healer.shutdown)
    threading.Thread(target=healer.run, daemon=True).start()
    app.run(host="127.0.0.1", port=5000, debug=False)
