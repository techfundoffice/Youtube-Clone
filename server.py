#!/usr/bin/env python3
import http.server
import socketserver
import os

# Change to the directory containing the static files
os.chdir('.')

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Add cache control headers to prevent caching issues
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

    def do_GET(self):
        # Handle root path to serve index.html
        if self.path == '/':
            self.path = '/index.html'
        return super().do_GET()

PORT = 5000
HOST = '0.0.0.0'

with socketserver.TCPServer((HOST, PORT), MyHTTPRequestHandler) as httpd:
    print(f"Server running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop the server")
    httpd.serve_forever()