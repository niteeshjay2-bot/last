"""
INFY Nest AI - Main Application
India's Smartest AI Powered Real Estate Platform

Run: python app.py
"""

import os
import sys
import json
import mimetypes
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse, unquote
from io import BytesIO

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import init_db, get_db, DATABASE_PATH
from template_engine import TemplateEngine
from routes import (
    get_session, handle_home, handle_properties, handle_property_detail,
    handle_prediction_page, handle_prediction_result, handle_custom_prediction,
    handle_recommendation_page, handle_recommendation_result,
    handle_login_page, handle_login, handle_register_page, handle_register,
    handle_logout, handle_profile, handle_add_favorite, handle_remove_favorite,
    handle_admin_dashboard, handle_admin_users, handle_admin_properties,
    handle_api_cities, handle_api_search, handle_api_predict, handle_api_stats,
)

# Initialize template engine
template_engine = TemplateEngine()

# Application port
PORT = 5000
HOST = '0.0.0.0'



class InfyNestHandler(BaseHTTPRequestHandler):
    """Main HTTP Request Handler for INFY Nest AI"""

    def log_message(self, format, *args):
        """Custom log format"""
        print(f"[INFY Nest AI] {args[0]}")

    def _send_response(self, content, status=200, content_type='text/html', headers=None):
        """Send HTTP response"""
        self.send_response(status)
        self.send_header('Content-Type', f'{content_type}; charset=utf-8')
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.end_headers()
        if isinstance(content, str):
            self.wfile.write(content.encode('utf-8'))
        else:
            self.wfile.write(content)

    def _redirect(self, location, session_id=None, clear_cookie=False):
        """Send redirect response"""
        self.send_response(302)
        self.send_header('Location', location)
        if session_id:
            self.send_header('Set-Cookie', f'session_id={session_id}; Path=/; HttpOnly')
        elif clear_cookie:
            self.send_header('Set-Cookie', 'session_id=; Path=/; HttpOnly; Max-Age=0; Expires=Thu, 01 Jan 1970 00:00:00 GMT')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def _get_session(self):
        """Get current session"""
        cookies = self.headers.get('Cookie', '')
        return get_session(cookies)

    def _parse_form_data(self):
        """Parse POST form data"""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            return {}
        body = self.rfile.read(content_length).decode('utf-8')
        parsed = parse_qs(body, keep_blank_values=True)
        # Convert to single values
        return {k: v[0] for k, v in parsed.items()}

    def _serve_static(self, path):
        """Serve static files"""
        static_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), path.lstrip('/'))
        if not os.path.exists(static_path) or not os.path.isfile(static_path):
            self._send_response("File not found", 404)
            return

        mime_type, _ = mimetypes.guess_type(static_path)
        if not mime_type:
            if static_path.endswith('.svg'):
                mime_type = 'image/svg+xml'
            elif static_path.endswith('.css'):
                mime_type = 'text/css'
            elif static_path.endswith('.js'):
                mime_type = 'application/javascript'
            else:
                mime_type = 'application/octet-stream'

        with open(static_path, 'rb') as f:
            content = f.read()

        self.send_response(200)
        self.send_header('Content-Type', mime_type)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'public, max-age=3600')
        self.end_headers()
        self.wfile.write(content)


    def do_GET(self):
        """Handle GET requests"""
        parsed = urlparse(self.path)
        path = parsed.path
        query_params = parse_qs(parsed.query)
        session = self._get_session()

        # Add session to template context
        template_engine.session = session

        try:
            # Static files
            if path.startswith('/static/'):
                self._serve_static(path)
                return

            # Home page
            if path == '/' or path == '/home':
                content = handle_home(template_engine)
                content = self._inject_session(content, session)
                self._send_response(content)
                return

            # Properties listing
            if path == '/properties':
                content = handle_properties(template_engine, query_params)
                content = self._inject_session(content, session)
                self._send_response(content)
                return

            # Property detail
            if path.startswith('/property/'):
                try:
                    property_id = int(path.split('/')[2])
                    content = handle_property_detail(template_engine, property_id)
                    if content:
                        content = self._inject_session(content, session)
                        self._send_response(content)
                    else:
                        self._send_response("Property not found", 404)
                except (ValueError, IndexError):
                    self._send_response("Invalid property ID", 400)
                return

            # AI Prediction page
            if path == '/predict':
                content = handle_prediction_page(template_engine)
                content = self._inject_session(content, session)
                self._send_response(content)
                return

            # Prediction for specific property
            if path.startswith('/predict/'):
                try:
                    property_id = int(path.split('/')[2])
                    content = handle_prediction_result(template_engine, property_id)
                    if content:
                        content = self._inject_session(content, session)
                        self._send_response(content)
                    else:
                        self._send_response("Property not found", 404)
                except (ValueError, IndexError):
                    self._send_response("Invalid property ID", 400)
                return

            # AI Recommendation page
            if path == '/recommend':
                content = handle_recommendation_page(template_engine)
                content = self._inject_session(content, session)
                self._send_response(content)
                return

            # Auth pages
            if path == '/login':
                content = handle_login_page(template_engine)
                self._send_response(content)
                return

            if path == '/register':
                content = handle_register_page(template_engine)
                self._send_response(content)
                return

            if path == '/logout':
                handle_logout(self.headers.get('Cookie', ''))
                self._redirect('/', clear_cookie=True)
                return

            # Profile
            if path == '/profile':
                if not session:
                    self._redirect('/login')
                    return
                content = handle_profile(template_engine, session)
                if content:
                    content = self._inject_session(content, session)
                    self._send_response(content)
                else:
                    self._redirect('/login')
                return

            # Favorites
            if path.startswith('/favorite/add/'):
                try:
                    property_id = int(path.split('/')[3])
                    handle_add_favorite(session, property_id)
                    self._redirect(f'/property/{property_id}')
                except (ValueError, IndexError):
                    self._redirect('/properties')
                return

            if path.startswith('/favorite/remove/'):
                try:
                    property_id = int(path.split('/')[3])
                    handle_remove_favorite(session, property_id)
                    self._redirect('/profile')
                except (ValueError, IndexError):
                    self._redirect('/profile')
                return

            # Admin pages
            if path == '/admin':
                content = handle_admin_dashboard(template_engine, session)
                if content:
                    content = self._inject_session(content, session)
                    self._send_response(content)
                else:
                    self._redirect('/login')
                return

            if path == '/admin/users':
                content = handle_admin_users(template_engine, session)
                if content:
                    content = self._inject_session(content, session)
                    self._send_response(content)
                else:
                    self._redirect('/login')
                return

            if path == '/admin/properties':
                content = handle_admin_properties(template_engine, session, query_params)
                if content:
                    content = self._inject_session(content, session)
                    self._send_response(content)
                else:
                    self._redirect('/login')
                return

            # API endpoints
            if path == '/api/cities':
                result = handle_api_cities(query_params)
                self._send_response(result, content_type='application/json')
                return

            if path == '/api/search':
                result = handle_api_search(query_params)
                self._send_response(result, content_type='application/json')
                return

            if path == '/api/predict':
                result = handle_api_predict(query_params)
                self._send_response(result, content_type='application/json')
                return

            if path == '/api/stats':
                result = handle_api_stats()
                self._send_response(result, content_type='application/json')
                return

            # 404
            self._send_response(self._render_404(), 404)

        except Exception as e:
            print(f"[ERROR] {e}")
            import traceback
            traceback.print_exc()
            self._send_response(f"<h1>500 Internal Server Error</h1><p>{str(e)}</p>", 500)


    def do_POST(self):
        """Handle POST requests"""
        parsed = urlparse(self.path)
        path = parsed.path
        session = self._get_session()
        form_data = self._parse_form_data()

        try:
            # Login
            if path == '/login':
                content, session_id = handle_login(template_engine, form_data)
                if session_id:
                    self._redirect('/', session_id)
                else:
                    self._send_response(content)
                return

            # Register
            if path == '/register':
                content, session_id = handle_register(template_engine, form_data)
                if session_id:
                    self._redirect('/', session_id)
                else:
                    self._send_response(content)
                return

            # Custom Prediction
            if path == '/predict':
                content = handle_custom_prediction(template_engine, form_data)
                content = self._inject_session(content, session)
                self._send_response(content)
                return

            # Recommendation
            if path == '/recommend':
                content = handle_recommendation_result(template_engine, form_data, session)
                content = self._inject_session(content, session)
                self._send_response(content)
                return

            self._send_response("Not Found", 404)

        except Exception as e:
            print(f"[ERROR] {e}")
            import traceback
            traceback.print_exc()
            self._send_response(f"<h1>500 Internal Server Error</h1><p>{str(e)}</p>", 500)

    def _inject_session(self, content, session):
        """Inject session info into rendered content"""
        if not content:
            return content
        if session:
            content = content.replace('{{SESSION_USERNAME}}', session.get('username', ''))
            content = content.replace('{{SESSION_ROLE}}', session.get('role', ''))
            content = content.replace('{{SESSION_LOGGED_IN}}', 'true')
        else:
            content = content.replace('{{SESSION_USERNAME}}', '')
            content = content.replace('{{SESSION_ROLE}}', '')
            content = content.replace('{{SESSION_LOGGED_IN}}', 'false')
        return content

    def _render_404(self):
        """Render 404 page"""
        return '''<!DOCTYPE html><html><head><title>404 - INFY Nest AI</title>
        <style>body{font-family:Arial;text-align:center;padding:100px;background:#0A192F;color:white;}
        h1{font-size:4em;color:#00C896;}a{color:#FFD700;}</style></head>
        <body><h1>404</h1><h2>Page Not Found</h2>
        <p>The page you're looking for doesn't exist.</p>
        <a href="/">Go Home</a></body></html>'''



def setup_application():
    """Setup application - ensure database exists and train models"""
    print("="*60)
    print("  INFY Nest AI")
    print("  India's Smartest AI Powered Real Estate Platform")
    print("="*60)

    # Check if database exists
    if not os.path.exists(DATABASE_PATH):
        print("\n[INFO] Database not found. Running seeder...")
        from seed_database import seed_database
        seed_database()
    else:
        print(f"\n[INFO] Database found at: {DATABASE_PATH}")
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as c FROM properties')
        count = cursor.fetchone()['c']
        print(f"[INFO] Total properties in database: {count}")
        conn.close()

    # Train AI model
    print("\n[INFO] Initializing AI Models...")
    from ai_model import ensure_model_trained
    ensure_model_trained()
    print("[INFO] AI Models ready!")


def run_server():
    """Start the HTTP server"""
    setup_application()

    server = HTTPServer((HOST, PORT), InfyNestHandler)
    print(f"\n{'='*60}")
    print(f"  Server running at: http://localhost:{PORT}")
    print(f"  Admin panel: http://localhost:{PORT}/admin")
    print(f"  Login: admin / admin123")
    print(f"{'='*60}")
    print(f"\n[INFO] Press Ctrl+C to stop the server\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Server stopped.")
        server.server_close()


if __name__ == '__main__':
    run_server()
