"""Robot Framework keywords for running the web app on an ephemeral port."""

import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from robot.api.deco import keyword, library


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from web import PELIT, Pelipalvelin  # noqa: E402


@library(scope="SUITE")
class WebTestServer:
    """Start and stop the actual app HTTP handler for a Robot suite."""

    def __init__(self):
        self.server = None
        self.thread = None

    @keyword("Start Web Server")
    def start_web_server(self):
        if self.server is not None:
            raise RuntimeError("The test web server is already running")
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Pelipalvelin)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @keyword("Get Web Server URL")
    def get_web_server_url(self):
        if self.server is None:
            raise RuntimeError("The test web server has not been started")
        return f"http://127.0.0.1:{self.server.server_port}"

    @keyword("Set Game Score")
    def set_game_score(self, session_id, player1_score, player2_score):
        game = PELIT[session_id]
        game["tuomari"].pelaaja1_pisteet = int(player1_score)
        game["tuomari"].pelaaja2_pisteet = int(player2_score)

    @keyword("Stop Web Server")
    def stop_web_server(self):
        if self.server is None:
            return
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.server = None
        self.thread = None
