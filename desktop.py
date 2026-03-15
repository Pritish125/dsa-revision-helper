import subprocess
import threading
import time
import sys
import os
import webview

PORT = 8501

def start_streamlit():
    # Find app.py in same folder as this script
    base = os.path.dirname(os.path.abspath(__file__))
    app  = os.path.join(base, "app.py")
    subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", app,
         "--server.port", str(PORT),
         "--server.headless", "true",
         "--browser.gatherUsageStats", "false",
         "--browser.serverAddress", "localhost",
         "--theme.base", "dark",
         "--theme.backgroundColor", "#1e1e1e",
         "--theme.secondaryBackgroundColor", "#252526",
         "--theme.textColor", "#d4d4d4",
         "--theme.primaryColor", "#569cd6",
        ],
        cwd=base
    )

def main():
    # Start Streamlit in background
    t = threading.Thread(target=start_streamlit, daemon=True)
    t.start()

    # Wait for it to boot
    print("Starting DSA Tracker...")
    time.sleep(4)

    # Open in native window — no browser tab
    webview.create_window(
        title     = "DSA Tracker",
        url       = f"http://localhost:{PORT}",
        width     = 1280,
        height    = 820,
        resizable = True,
        min_size  = (900, 600),
    )
    webview.start()

if __name__ == "__main__":
    main()
