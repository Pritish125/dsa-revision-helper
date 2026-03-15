"""
launcher.py  –  Entry point for the PyInstaller .exe
Starts the Streamlit server in a background thread, then opens the browser.
"""
import sys
import os
import threading
import time
import webbrowser
import subprocess

PORT = 8501
URL  = f"http://localhost:{PORT}"

def find_app():
    """Locate app.py whether running from source or from frozen exe."""
    if getattr(sys, "frozen", False):
        # Running as .exe — files are in sys._MEIPASS
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "app.py")


def run_streamlit():
    app = find_app()
    args = [
        sys.executable if not getattr(sys, "frozen", False) else os.path.join(sys._MEIPASS, "streamlit"),
        "-m", "streamlit", "run", app,
        "--server.port", str(PORT),
        "--server.headless", "true",
        "--browser.gatherUsageStats", "false",
        "--theme.base", "dark",
        "--theme.backgroundColor", "#1e1e1e",
        "--theme.secondaryBackgroundColor", "#252526",
        "--theme.textColor", "#d4d4d4",
        "--theme.primaryColor", "#569cd6",
    ]

    # When frozen, use streamlit CLI directly
    if getattr(sys, "frozen", False):
        from streamlit.web import cli as stcli
        sys.argv = [
            "streamlit", "run", app,
            "--server.port", str(PORT),
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false",
            "--theme.base", "dark",
            "--theme.backgroundColor", "#1e1e1e",
            "--theme.secondaryBackgroundColor", "#252526",
            "--theme.textColor", "#d4d4d4",
            "--theme.primaryColor", "#569cd6",
        ]
        stcli.main()
    else:
        subprocess.run([sys.executable, "-m", "streamlit", "run", app,
            "--server.port", str(PORT),
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false",
        ])


def open_browser():
    time.sleep(3)
    webbrowser.open(URL)


if __name__ == "__main__":
    # Open browser in background
    t = threading.Thread(target=open_browser, daemon=True)
    t.start()
    # Start Streamlit (blocks)
    run_streamlit()
