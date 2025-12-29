import threading
import logging

from flask import Flask, jsonify, redirect, render_template, request, url_for

import main
from store import Store

app = Flask(__name__)
logger = logging.getLogger(__name__)


class ThreadFlag:
    """Thread management for automation tasks."""
    all_thread = None


@app.route("/")
def index():
    """Render the main index page."""
    if Store.mode == "Auto":
        return render_template("index.html", status=Store.Auto.status)
    if Store.mode == "Manual":
        return render_template("index.html", status=Store.Manual.status)
    return render_template("index.html", status="None")


@app.route("/run", methods=["POST"])
def scrap():
    """Start the scraping automation."""
    try:
        url = request.form.get("url", "")
        interval = request.form.get("interval", "10")
        mode = request.form.get("flag", "auto")
        
        logger.info(f"Run request: mode={mode}, url={url}, interval={interval}")
        
        if not Store.flag:
            if (
                ThreadFlag.all_thread
                and ThreadFlag.all_thread.is_alive()
                and Store.status == "stopped"
            ):
                return jsonify({"status": "rerun 5min"}), 400
            
            try:
                if mode == "manual":
                    ThreadFlag.all_thread = threading.Thread(
                        target=main.manual_run, args=(url,), daemon=True
                    )
                else:
                    ThreadFlag.all_thread = threading.Thread(
                        target=main.all_run, args=(interval,), daemon=True
                    )
                ThreadFlag.all_thread.start()
                Store.flag = True
                Store.status = "started"
            except Exception as e:
                logger.error(f"Failed to start thread: {e}")
                return jsonify({"status": "error", "message": str(e)}), 500
        else:
            Store.status = "running"

        return jsonify({"status": Store.status})
    except Exception as e:
        logger.error(f"Error in scrap endpoint: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/stop", methods=["POST"])
def stop():
    """Stop the scraping automation."""
    try:
        Store.flag = False
        Store.status = "stopped"
        logger.info("Automation stopped")
        return jsonify({"status": Store.status})
    except Exception as e:
        logger.error(f"Error in stop endpoint: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors by redirecting to index."""
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    # Run Flask app (use environment variables for production)
    app.run(host="0.0.0.0", debug=True, port=8080)
