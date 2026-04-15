import subprocess
import time
import webbrowser


def launch() -> None:
    process = subprocess.Popen(
        ["uv", "run", "uvicorn", "sunmount_aic.app:app", "--host", "127.0.0.1", "--port", "8000"],
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
    )
    try:
        time.sleep(1.5)
        webbrowser.open("http://127.0.0.1:8000")
        print("Desktop-mode launcher opened browser app window.")
        print("Press Ctrl+C to stop.")
        process.wait()
    except KeyboardInterrupt:
        process.terminate()


if __name__ == "__main__":
    launch()

