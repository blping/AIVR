"""Serve the BC CAVE viewer locally without exposing the project to the network."""

import argparse
import base64
import hashlib
import json
import math
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socketserver
import struct
import threading
import webbrowser


class WebSocketPeer:
    def __init__(self, connection):
        self.connection = connection
        self.lock = threading.Lock()

    def send_text(self, text):
        payload = text.encode("utf-8")
        size = len(payload)
        if size < 126:
            frame = bytes((0x81, size)) + payload
        elif size <= 0xFFFF:
            frame = bytes((0x81, 126)) + struct.pack("!H", size) + payload
        else:
            frame = bytes((0x81, 127)) + struct.pack("!Q", size) + payload
        with self.lock:
            self.connection.sendall(frame)


class SelectionWebSocketHandler(socketserver.StreamRequestHandler):
    def handle(self):
        request_line = self.rfile.readline(4096).decode("ascii", "replace").strip()
        headers = {}
        while True:
            line = self.rfile.readline(8192)
            if not line or line in (b"\r\n", b"\n"):
                break
            key, separator, value = line.decode("ascii", "replace").partition(":")
            if separator:
                headers[key.strip().lower()] = value.strip()
        if request_line != "GET /ws HTTP/1.1" or headers.get("upgrade", "").lower() != "websocket":
            self.wfile.write(b"HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\n")
            return
        key = headers.get("sec-websocket-key")
        if not key:
            self.wfile.write(b"HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n")
            return
        accept = base64.b64encode(hashlib.sha1(
            (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()).decode("ascii")
        self.wfile.write(("HTTP/1.1 101 Switching Protocols\r\n"
                          "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                          f"Sec-WebSocket-Accept: {accept}\r\n\r\n").encode("ascii"))
        peer = WebSocketPeer(self.request)
        self.server.peers.add(peer)
        print("[BC-CAVE] Unity WebSocket connected", flush=True)
        try:
            while True:
                first = self.rfile.read(2)
                if len(first) != 2:
                    break
                opcode = first[0] & 0x0F
                masked = bool(first[1] & 0x80)
                size = first[1] & 0x7F
                if size == 126:
                    raw = self.rfile.read(2)
                    if len(raw) != 2: break
                    size = struct.unpack("!H", raw)[0]
                elif size == 127:
                    raw = self.rfile.read(8)
                    if len(raw) != 8: break
                    size = struct.unpack("!Q", raw)[0]
                if size > 65536:
                    break
                mask = self.rfile.read(4) if masked else b""
                payload = self.rfile.read(size)
                if len(payload) != size: break
                if masked:
                    payload = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
                if opcode == 8:
                    self.request.sendall(b"\x88\x00")
                    break
                if opcode == 9:
                    self.request.sendall(bytes((0x8A, len(payload))) + payload)
        except (ConnectionError, OSError):
            pass
        finally:
            self.server.peers.discard(peer)
            print("[BC-CAVE] Unity WebSocket disconnected", flush=True)


class SelectionWebSocketServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, handler):
        super().__init__(address, handler)
        self.peers = set()
        self.peers_lock = threading.Lock()
        self.visibility_state = {}
        self.visibility_lock = threading.Lock()
        self.section_cut_state = {"enabled": False, "axis": 1, "position": 0.0, "reverse": False}

    def update_visibility(self, layer):
        with self.visibility_lock:
            self.visibility_state[layer["layerId"]] = layer

    def replace_visibility(self, layers):
        with self.visibility_lock:
            self.visibility_state = {layer["layerId"]: layer for layer in layers}

    def get_visibility_snapshot(self):
        with self.visibility_lock:
            return list(self.visibility_state.values())

    def update_section_cut(self, section_cut):
        with self.visibility_lock:
            self.section_cut_state = section_cut

    def get_section_cut_state(self):
        with self.visibility_lock:
            return dict(self.section_cut_state)

    def broadcast(self, event):
        with self.peers_lock:
            peers = list(self.peers)
        for peer in peers:
            try:
                peer.send_text(event)
            except OSError:
                with self.peers_lock:
                    self.peers.discard(peer)


class ViewerHandler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".glb": "model/gltf-binary"}

    def do_GET(self):
        if self.path == "/visibility":
            payload = json.dumps({
                "modelId": "BC-CAVE",
                "layers": self.server.selection_socket.get_visibility_snapshot(),
                "sectionCut": self.server.selection_socket.get_section_cut_state(),
            }, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(payload)
            return
        super().do_GET()

    def do_POST(self):
        if self.path not in ("/selection", "/visibility"):
            self.send_error(404, "Endpoint not found")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 16_384:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")

            if self.path == "/visibility":
                layers = data.get("layers")
                if data.get("type") != "SYNC_LAYER_VISIBILITY" or data.get("modelId") != "BC-CAVE":
                    raise ValueError("Visibility snapshot requires SYNC_LAYER_VISIBILITY and modelId BC-CAVE")
                if not isinstance(layers, list):
                    raise ValueError("Visibility snapshot requires a layers array")
                snapshot = []
                for layer in layers:
                    if not isinstance(layer, dict):
                        raise ValueError("Each visibility layer must be an object")
                    layer_id, name, visible = layer.get("layerId"), layer.get("layer"), layer.get("visible")
                    if not isinstance(layer_id, str) or not layer_id.strip() or not isinstance(name, str) or not name.strip():
                        raise ValueError("Each visibility layer requires non-empty layerId and layer strings")
                    if not isinstance(visible, bool):
                        raise ValueError("Each visibility layer requires a boolean visible value")
                    snapshot.append({"layerId": layer_id, "layer": name, "visible": visible})
                section_cut = data.get("sectionCut")
                if not isinstance(section_cut, dict):
                    raise ValueError("Visibility snapshot requires a sectionCut object")
                axis = section_cut.get("axis")
                position = section_cut.get("position")
                enabled = section_cut.get("enabled")
                reverse = section_cut.get("reverse")
                if isinstance(axis, bool) or not isinstance(axis, int) or axis not in (0, 1, 2):
                    raise ValueError("Section cut axis must be 0 (X), 1 (Y), or 2 (Z)")
                if isinstance(position, bool) or not isinstance(position, (int, float)) or not math.isfinite(position):
                    raise ValueError("Section cut position must be a finite number")
                if not isinstance(enabled, bool) or not isinstance(reverse, bool):
                    raise ValueError("Section cut enabled and reverse must be booleans")
                self.server.selection_socket.replace_visibility(snapshot)
                self.server.selection_socket.update_section_cut({
                    "enabled": enabled, "axis": axis, "position": float(position), "reverse": reverse,
                })
            elif data.get("type") == "SELECT_ELEMENT":
                model_id = data.get("modelId")
                element_id = data.get("elementId")
                name = data.get("name")
                layer = data.get("layer")
                if not all(isinstance(value, str) and value.strip() for value in
                           (model_id, element_id, name, layer)):
                    raise ValueError("SELECT_ELEMENT requires non-empty modelId, elementId, name and layer strings")
                print("\n========== BIM ELEMENT SELECTED ==========", flush=True)
                print(f"Model: {model_id}", flush=True)
                print(f"ID:    {element_id}", flush=True)
                print(f"Name:  {name}", flush=True)
                print(f"Layer: {layer}", flush=True)
                print("==========================================\n", flush=True)
            elif data.get("type") == "CLEAR_SELECTION":
                if data.get("modelId", "BC-CAVE") != "BC-CAVE":
                    raise ValueError("Unsupported modelId")
                print("\n[BC-CAVE selection cleared]\n", flush=True)
            elif data.get("type") == "SET_LAYER_VISIBILITY":
                layer_id = data.get("layerId")
                layer = data.get("layer")
                visible = data.get("visible")
                if data.get("modelId") != "BC-CAVE":
                    raise ValueError("Unsupported modelId")
                if not all(isinstance(value, str) and value.strip() for value in (layer_id, layer)):
                    raise ValueError("SET_LAYER_VISIBILITY requires non-empty layerId and layer strings")
                if not isinstance(visible, bool):
                    raise ValueError("SET_LAYER_VISIBILITY requires a boolean visible value")
                self.server.selection_socket.update_visibility({
                    "layerId": layer_id, "layer": layer, "visible": visible,
                })
            elif data.get("type") == "SET_SECTION_CUT":
                axis = data.get("axis")
                position = data.get("position")
                enabled = data.get("enabled")
                reverse = data.get("reverse")
                if data.get("modelId") != "BC-CAVE":
                    raise ValueError("Unsupported modelId")
                if isinstance(axis, bool) or not isinstance(axis, int) or axis not in (0, 1, 2):
                    raise ValueError("SET_SECTION_CUT axis must be 0 (X), 1 (Y), or 2 (Z)")
                if isinstance(position, bool) or not isinstance(position, (int, float)) or not math.isfinite(position):
                    raise ValueError("SET_SECTION_CUT position must be a finite number")
                if not isinstance(enabled, bool) or not isinstance(reverse, bool):
                    raise ValueError("SET_SECTION_CUT enabled and reverse must be booleans")
                section_cut = {"enabled": enabled, "axis": axis,
                               "position": float(position), "reverse": reverse}
                self.server.selection_socket.update_section_cut(section_cut)
                data["position"] = float(position)
                axis_name = ("X", "Y", "Z")[axis]
                print(f"[BC-CAVE] Section cut: enabled={enabled}, axis={axis_name}, "
                      f"position={position:.2f} m, reverse={reverse}", flush=True)
            else:
                raise ValueError("Unknown selection event")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            self.send_error(400, str(error))
            return

        self.send_response(204)
        self.end_headers()
        if self.path == "/selection":
            self.server.selection_socket.broadcast(json.dumps(data, ensure_ascii=False, separators=(",", ":")))

    def end_headers(self):
        if self.path.endswith(".glb"):
            self.send_header("Cache-Control", "public, max-age=86400")
        else:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--ws-port", type=int, default=8766)
    parser.add_argument("--open", action="store_true", help="Open the viewer after the server is ready")
    args = parser.parse_args()
    handler = partial(ViewerHandler, directory=Path(__file__).parent / "web-viewer")
    selection_socket = SelectionWebSocketServer(("127.0.0.1", args.ws_port), SelectionWebSocketHandler)
    selection_socket_thread = threading.Thread(target=selection_socket.serve_forever, daemon=True)
    selection_socket_thread.start()
    print(f"BC CAVE WebSocket: ws://127.0.0.1:{args.ws_port}/ws", flush=True)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        server.selection_socket = selection_socket
        url = f"http://127.0.0.1:{args.port}/"
        print(f"BC CAVE: {url}", flush=True)
        if args.open:
            webbrowser.open(url)
        server.serve_forever()
