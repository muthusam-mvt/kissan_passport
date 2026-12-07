import sys
import os
import socket
import argparse

backend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

def check_port(host: str, port: int) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind((host, port))
        s.close()
        return True
    except Exception:
        return False

def find_open_port(host: str, preferred: int) -> int:
    if check_port(host, preferred):
        return preferred
    for p in [8001, 8080, 5000, 8008, 8888]:
        if check_port(host, p):
            return p
    return preferred

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Kisan Passport Server Launcher")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")), help="Port to run on")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to bind (default: 127.0.0.1)")
    args = parser.parse_args()

    active_port = args.port
    if not check_port(args.host, active_port):
        open_port = find_open_port(args.host, active_port)
        print("=" * 65)
        print(f"⚠️ Port {active_port} is restricted by Windows permissions [WinError 10013].")
        print(f"✓ Automatically switching to available port: {open_port}")
        print("=" * 65)
        active_port = open_port

    import uvicorn
    print("=" * 65)
    print("🌾 Kisan Passport — Server Ready")
    print("=" * 65)
    print(f"• Unified Web Portal: http://{args.host}:{active_port}/portal")
    print(f"• Swagger API Docs:   http://{args.host}:{active_port}/docs")
    print(f"• Public Trace Demo:  http://{args.host}:{active_port}/trace/soya-baramati-2026-demo")
    print("=" * 65)
    print(f"Starting server on http://{args.host}:{active_port} ... (Press Ctrl+C to stop)\n")

    uvicorn.run("app.main:app", host=args.host, port=active_port, reload=True, app_dir=backend_path)
