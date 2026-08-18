import threading, time, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from app import app as flask_app

def start_flask():
    flask_app.run(port=5001, debug=False, use_reloader=False, threaded=True)

def wait_for_server():
    import urllib.request
    for _ in range(50):
        try:
            urllib.request.urlopen("http://localhost:5001", timeout=1)
            return True
        except:
            time.sleep(0.2)
    return False

if __name__ == "__main__":
    threading.Thread(target=start_flask, daemon=True).start()
    print("Starting Lead Radar...")
    if not wait_for_server():
        print("Server failed to start")
        sys.exit(1)
    try:
        import webview
        window = webview.create_window("Lead Radar", "http://localhost:5001",
            width=1400, height=900, min_size=(1024, 700), resizable=True)
        webview.start(debug=False)
    except ImportError:
        import subprocess
        subprocess.Popen(["xdg-open", "http://localhost:5001"])
        print("pywebview not installed — opened in browser instead")
        print("Install with: pip install pywebview --break-system-packages")
        input("Press Enter to stop the server...")
