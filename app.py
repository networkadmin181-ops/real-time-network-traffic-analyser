from flask import Flask, render_template, jsonify
from datetime import datetime
from collections import Counter
import threading, random, os

app = Flask(__name__)
packets = []
lock = threading.Lock()
ALLOW_LIVE_CAPTURE = os.environ.get("ALLOW_LIVE_CAPTURE", "false").lower() == "true"
capture_state = {"running": False, "mode": "demo", "message": "Demo traffic is sample data, not a measurement of your network."}

def demo_packet():
    protocols = ["TCP", "UDP", "DNS", "HTTP", "HTTPS", "ICMP"]
    protocol = random.choices(protocols, weights=[35, 18, 12, 8, 22, 5])[0]
    src = random.choice(["192.168.1.10", "192.168.1.12", "10.0.0.5", "192.168.1.20"])
    dst = random.choice(["8.8.8.8", "1.1.1.1", "142.250.72.14", "192.168.1.1"])
    ports = {"TCP": (random.choice([443, 80, 22, 8080]), random.choice([50000, 51000, 52000])),
             "UDP": (53, random.choice([53000, 53001])), "DNS": (53, 53000),
             "HTTP": (80, 51000), "HTTPS": (443, 52000), "ICMP": (None, None)}
    sp, dp = ports[protocol]
    return {"time": datetime.now().strftime("%H:%M:%S"), "source": src, "destination": dst,
            "protocol": protocol, "src_port": sp, "dst_port": dp, "bytes": random.randint(64, 1500)}

def add_demo_packets(n=1):
    with lock:
        for _ in range(n):
            packets.insert(0, demo_packet())
        del packets[200:]

def live_capture():
    try:
        from scapy.all import sniff, IP, TCP, UDP, ICMP
        def handle(pkt):
            if not pkt.haslayer(IP):
                return
            ip = pkt[IP]
            proto, sport, dport = "OTHER", None, None
            if pkt.haslayer(TCP):
                proto, sport, dport = "TCP", int(pkt[TCP].sport), int(pkt[TCP].dport)
            elif pkt.haslayer(UDP):
                proto, sport, dport = "UDP", int(pkt[UDP].sport), int(pkt[UDP].dport)
                if sport == 53 or dport == 53: proto = "DNS"
            elif pkt.haslayer(ICMP):
                proto = "ICMP"
            row = {"time": datetime.now().strftime("%H:%M:%S"), "source": ip.src,
                   "destination": ip.dst, "protocol": proto, "src_port": sport,
                   "dst_port": dport, "bytes": len(pkt)}
            with lock:
                packets.insert(0, row)
                del packets[200:]
        sniff(prn=handle, store=False, stop_filter=lambda _: not capture_state["running"])
    except Exception as exc:
        capture_state.update(running=False, mode="demo",
            message=f"Live capture unavailable: {exc}. Showing demo traffic instead.")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/manifest.webmanifest")
def manifest():
    return app.send_static_file("manifest.webmanifest")

@app.route("/service-worker.js")
def service_worker():
    response = app.send_static_file("service-worker.js")
    response.headers["Service-Worker-Allowed"] = "/"
    response.headers["Content-Type"] = "application/javascript"
    return response

@app.route("/api/stats")
def stats():
    if capture_state["mode"] == "demo":
        add_demo_packets(random.randint(1, 4))
    with lock:
        rows = list(packets)
    counts = Counter(p["protocol"] for p in rows)
    return jsonify({"packets": rows[:50], "total": len(rows),
                    "bytes": sum(p["bytes"] for p in rows),
                    "protocols": dict(counts), "state": capture_state})

@app.route("/api/demo", methods=["POST"])
def demo():
    capture_state.update(running=False, mode="demo",
        message="Demo traffic is sample data, not a measurement of your network.")
    add_demo_packets(8)
    return jsonify({"ok": True})

@app.route("/api/live/start", methods=["POST"])
def start_live():
    if not ALLOW_LIVE_CAPTURE:
        return jsonify({"ok": False, "message": "Live capture is disabled on this hosted build. Run locally on an authorised machine to use Scapy."}), 403
    if capture_state["running"]:
        return jsonify({"ok": True, "message": "Capture is already running."})
    capture_state.update(running=True, mode="live", message="Live capture requested on this host.")
    threading.Thread(target=live_capture, daemon=True).start()
    return jsonify({"ok": True, "message": capture_state["message"]})

@app.route("/api/live/stop", methods=["POST"])
def stop_live():
    capture_state.update(running=False, mode="demo",
        message="Live capture stopped. Demo traffic is shown.")
    return jsonify({"ok": True})

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    add_demo_packets(25)
    app.run(host="127.0.0.1", port=5000, debug=False)
