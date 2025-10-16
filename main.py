#!/usr/bin/env python3
"""
YouTube Scrapping Application - Main Entry Point

A professional, modular Flask application for scraping and analyzing
YouTube and Reddit comments with AI-powered query generation.

Author: Refactored with modern architecture
Version: 2.1 - Modern Modular Architecture
"""

import os
import sys
import logging
from pathlib import Path
from datetime import timedelta

# Add project root to Python path for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from flask import Flask, jsonify, session
from werkzeug.exceptions import HTTPException
from config import get_config

# Import service instances
from services.database import db_service
from services.ai_service import ai_service
from services.youtube_service import youtube_service
from services.reddit_service import reddit_service
from services.comment_fetcher import comment_fetcher
from services.report_service import report_service

# Import route blueprints
from routes.database_routes import database_bp
from routes.search_routes import search_bp
from routes.testing_routes import testing_bp
from routes.dashboard_routes import dashboard_bp
from routes.report_routes import report_bp
from routes.auth_routes import auth_bp

# Initialize Flask app instance
app = Flask(__name__)

# Flag to track if app has been configured
_app_configured = False

# Basic configuration for production deployment  
try:
    environment = os.getenv('FLASK_ENV', 'production')
    config_class = get_config(environment)
    app.config.from_object(config_class)
    
    # Configure session
    app.config['SESSION_PERMANENT'] = False
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
    
    print(f"✅ App configured for {environment} environment")
except Exception as e:
    print(f"⚠️ Warning: Configuration error: {e}")
    # Use minimal config for emergency startup
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['DEBUG'] = False


def configure_app(app: Flask, environment='development'):
    """
    Configure Flask application with all necessary components
    
    Args:
        app (Flask): Flask application instance
        environment (str): Configuration environment ('development', 'production', 'testing')
        
    Returns:
        Flask: Configured Flask application instance
    """
    
    # Check if app is already configured to prevent duplicate configuration
    if hasattr(app, '_configured') and app._configured:
        app.logger.info("App already configured, skipping...")
        return app
    
    app.logger.info(f"Configuring Flask app for {environment} environment...")
    
    # Load configuration
    config_class = get_config(environment)
    app.config.from_object(config_class)
    
    # Set up session configuration for authentication
    app.config['SECRET_KEY'] = app.config.get('SECRET_KEY', 'your-secret-key-change-in-production')
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)  # Remember me duration
    
    # Session security settings
    app.config['SESSION_COOKIE_SECURE'] = environment == 'production'  # HTTPS only in production
    app.config['SESSION_COOKIE_HTTPONLY'] = True  # Prevent XSS
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # CSRF protection
    
    # Store environment in app config for reference
    app.config['ENVIRONMENT'] = environment
    
    # Initialize services
    initialize_services(app)
    
    # Register blueprints
    register_blueprints(app)
    
    # Setup error handlers
    setup_error_handlers(app)
    
    # Setup health check endpoint
    setup_health_check(app)
    
    # Mark app as configured to prevent duplicate initialization
    app._configured = True
    
    # Log successful initialization
    app.logger.info(f"Flask application configured successfully in {environment} mode")
    
    return app


def initialize_services(app: Flask):
    """Initialize all application services"""
    app.logger.info("Initializing application services...")
    
    try:
        # Attach existing service instances to the app
        app.db_service = db_service
        app.ai_service = ai_service
        app.youtube_service = youtube_service
        app.reddit_service = reddit_service
        app.comment_fetcher = comment_fetcher
        app.report_service = report_service
        
        # Test service availability
        if app.ai_service.is_available():
            app.logger.info("AI service (Gemini) is available")
        else:
            app.logger.warning("AI service is not available - check GEMINI_API_KEY")
        
        if app.report_service.is_available():
            app.logger.info("Report generation service is available")
        else:
            app.logger.warning("Report generation service is not available - check GEMINI_API_KEY")
        
        if app.youtube_service:
            app.logger.info("YouTube service initialized successfully")
        else:
            app.logger.warning("YouTube service not available - check YOUTUBE_API_KEY")
        
        if app.reddit_service:
            app.logger.info("Reddit service initialized successfully")
        else:
            app.logger.warning("Reddit service not available - check Reddit credentials")
        
        # Test database connection
        try:
            success, message = app.db_service.test_connection()
            if success:
                app.logger.info(f"Database service: {message}")
            else:
                app.logger.warning(f"Database service: {message}")
        except Exception as e:
            app.logger.warning(f"Database connection test failed: {e}")
        
        app.logger.info("All services initialized successfully")
        
    except Exception as e:
        app.logger.error(f"Error initializing services: {e}")
        raise


def register_blueprints(app: Flask):
    """Register all application blueprints"""
    app.logger.info("Registering application blueprints...")
    
    try:
        # Check if blueprints are already registered to avoid duplicates
        registered_blueprints = [bp.name for bp in app.blueprints.values()]
        
        # Register authentication routes
        if 'auth' not in registered_blueprints:
            app.register_blueprint(auth_bp)
            app.logger.info("✅ Auth blueprint registered")
        
        # Register database routes
        if 'database' not in registered_blueprints:
            app.register_blueprint(database_bp, url_prefix='/api/database')
            app.logger.info("✅ Database blueprint registered")
        
        # Register search routes  
        if 'search' not in registered_blueprints:
            app.register_blueprint(search_bp, url_prefix='/api')
            app.logger.info("✅ Search blueprint registered")
        
        # Register dashboard API routes
        if 'dashboard' not in registered_blueprints:
            app.register_blueprint(dashboard_bp)
            app.logger.info("✅ Dashboard blueprint registered")
        
        # Register testing routes (includes main page)
        if 'testing' not in registered_blueprints:
            app.register_blueprint(testing_bp)
            app.logger.info("✅ Testing blueprint registered")
        
        # Register report routes
        if 'report' not in registered_blueprints:
            app.register_blueprint(report_bp)
            app.logger.info("✅ Report blueprint registered")
        
        app.logger.info("All blueprints registered successfully")
        
    except Exception as e:
        app.logger.error(f"Error registering blueprints: {e}")
        raise


def setup_error_handlers(app: Flask):
    """Setup global error handlers"""
    
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 errors"""
        return jsonify({
            'error': 'Resource not found',
            'message': 'The requested resource could not be found on this server.',
            'status_code': 404
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        app.logger.error(f"Internal server error: {error}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred. Please try again later.',
            'status_code': 500
        }), 500
    
    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 errors"""
        return jsonify({
            'error': 'Bad request',
            'message': 'The request could not be understood by the server.',
            'status_code': 400
        }), 400
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle all other HTTP exceptions"""
        return jsonify({
            'error': error.name,
            'message': error.description,
            'status_code': error.code
        }), error.code
    
    app.logger.info("Error handlers configured successfully")


def setup_health_check(app: Flask):
    """Setup application health check endpoint"""
    
    @app.route('/health')
    def health_check():
        """Application health check endpoint"""
        try:
            # Basic service health checks
            services_status = {
                'database': 'unknown',
                'ai_service': 'available' if app.ai_service and app.ai_service.is_available() else 'unavailable',
                'youtube_service': 'available' if app.youtube_service else 'unavailable',
                'reddit_service': 'available' if app.reddit_service else 'unavailable'
            }
            
            # Check database connection if available
            if app.db_service:
                try:
                    success, _ = app.db_service.test_connection()
                    services_status['database'] = 'connected' if success else 'disconnected'
                except Exception:
                    services_status['database'] = 'error'
            
            # Determine overall health
            critical_services = ['ai_service', 'youtube_service']  # These are critical for basic functionality
            overall_health = 'healthy'
            
            for service in critical_services:
                if services_status.get(service) == 'unavailable':
                    overall_health = 'degraded'
                    break
            
            return jsonify({
                'status': overall_health,
                'environment': app.config.get('ENVIRONMENT', 'unknown'),
                'debug': app.config.get('DEBUG', False),
                'services': services_status,
                'version': '2.1'
            })
            
        except Exception as e:
            app.logger.error(f"Health check error: {e}")
            return jsonify({
                'status': 'unhealthy',
                'error': str(e)
            }), 500


def setup_directories():
    """Create necessary directories for the application"""
    directories = ['data', 'history', 'logs']
    
    for directory in directories:
        dir_path = project_root / directory
        dir_path.mkdir(exist_ok=True)
        print(f"📁 Directory ensured: {dir_path}")


def setup_logging(app: Flask) -> None:
    """Configure application logging"""
    log_level = logging.DEBUG if app.config.get('DEBUG', False) else logging.INFO
    
    # Create logs directory
    logs_dir = project_root / 'logs'
    logs_dir.mkdir(exist_ok=True)
    
    # Configure logging format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # File handler
    file_handler = logging.FileHandler(logs_dir / 'youtube_scraper.log')
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # Configure app logger
    app.logger.setLevel(log_level)
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)
    
    # Configure werkzeug logger (Flask's internal logger)
    werkzeug_logger = logging.getLogger('werkzeug')
    werkzeug_logger.setLevel(logging.INFO)
    werkzeug_logger.addHandler(file_handler)


def validate_environment():
    """Validate critical environment variables and dependencies"""
    print("🔍 Validating environment...")
    
    try:
        # Test configuration loading
        config = get_config()
        config.validate_required_env_vars()
        print("✅ Environment validation completed")
        return True
        
    except ValueError as e:
        print(f"❌ Environment validation failed: {e}")
        print("\n💡 Please ensure the following:")
        print("   1. Create a .env file in the project root")
        print("   2. Add your YouTube API key: YOUTUBE_API_KEY=your_key_here")
        print("   3. Optionally add MongoDB URI for database features")
        print("   4. Optionally add Reddit API credentials for Reddit integration")
        return False
    
    except Exception as e:
        print(f"❌ Unexpected error during validation: {e}")
        return False


def display_startup_info(app: Flask):
    """Display application startup information"""
    config_name = os.getenv('FLASK_ENV', 'development')
    
    print("\n" + "="*60)
    print("🚀 YouTube Scrapping Application v2.1")
    print("="*60)
    print(f"📊 Environment: {config_name}")
    print(f"🐛 Debug Mode: {app.config.get('DEBUG', False)}")
    print(f"🗄️  Database: {app.config.get('MONGODB_DATABASE', 'Not configured')}")
    print(f"📁 Data Directory: {project_root / 'data'}")
    print(f"📜 History Directory: {project_root / 'history'}")
    print(f"📋 Logs Directory: {project_root / 'logs'}")
    print("="*60)
    
    # Display available routes
    print("\n🌐 Available Endpoints:")
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append({
            'endpoint': rule.endpoint,
            'methods': list(rule.methods - {'HEAD', 'OPTIONS'}),
            'path': str(rule.rule)
        })
    
    # Group routes by blueprint
    route_groups = {}
    for route in routes:
        blueprint = route['endpoint'].split('.')[0] if '.' in route['endpoint'] else 'main'
        if blueprint not in route_groups:
            route_groups[blueprint] = []
        route_groups[blueprint].append(route)
    
    for blueprint, blueprint_routes in route_groups.items():
        print(f"\n📋 {blueprint.upper()} Routes:")
        for route in blueprint_routes:
            methods_str = ', '.join(route['methods'])
            print(f"   {route['path']} [{methods_str}]")
    
    print("\n" + "="*60)


def main():
    """Main application entry point"""
    print("🚀 Starting YouTube Scrapping Application...")
    
    try:
        # Setup project directories
        setup_directories()
        
        # Validate environment
        if not validate_environment():
            print("\n❌ Application startup failed due to environment issues")
            sys.exit(1)
        
        # Get environment configuration
        environment = os.getenv('FLASK_ENV', 'development')
        print(f"🔧 Loading {environment} configuration...")
        
        # Configure the Flask app instance
        configure_app(app, environment)
        
        # Setup logging
        setup_logging(app)
        
        # Display startup information
        display_startup_info(app)
        
        # Get runtime configuration
        host = os.getenv('FLASK_HOST', '127.0.0.1')
        port = int(os.getenv('FLASK_PORT', '5000'))
        debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
        
        print(f"\n🌍 Server starting on http://{host}:{port}")
        print("📝 Access the web interface to start scraping!")
        
        if debug:
            print("⚠️  Debug mode is enabled - do not use in production!")
        
        print("\n💡 Press Ctrl+C to stop the server")
        print("="*60 + "\n")
        
        # Start the Flask development server with better Windows socket handling
        try:
            # Check if port is already in use
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                print(f"⚠️  Port {port} is already in use, trying alternative ports...")
                alternative_ports = [port + 1, port + 2, 8000, 8080, 3000]
                port_found = False
                
                for alt_port in alternative_ports:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    result = sock.connect_ex((host, alt_port))
                    sock.close()
                    
                    if result != 0:  # Port is available
                        port = alt_port
                        port_found = True
                        print(f"✅ Using port {alt_port}")
                        break
                
                if not port_found:
                    print("❌ No available ports found")
                    sys.exit(1)
            
            # Start Flask with Windows-optimized settings
            app.run(
                host=host,
                port=port,
                debug=debug,
                use_reloader=False,  # Disable reloader to avoid socket issues
                threaded=True,
                use_debugger=debug,
                load_dotenv=False,
                passthrough_errors=False
            )
            
        except OSError as e:
            if "10038" in str(e) or "socket" in str(e).lower():
                print(f"\n❌ Socket error detected: {e}")
                print("🔧 Attempting to start with alternative configuration...")
                
                # Try alternative ports with different settings
                alternative_ports = [port + 1, port + 2, 8000, 8080, 3000]
                for alt_port in alternative_ports:
                    try:
                        print(f"   Trying port {alt_port}...")
                        app.run(
                            host=host,
                            port=alt_port,
                            debug=debug,
                            use_reloader=debug,
                            threaded=True,
                            use_debugger=debug,
                            load_dotenv=False,
                            passthrough_errors=False
                        )
                        break
                    except OSError:
                        continue
                else:
                    print("❌ All alternative ports failed. Please:")
                    print("   1. Close any other applications using these ports")
                    print("   2. Restart your terminal/command prompt")
                    print("   3. Try running: netstat -ano | findstr :5000")
                    raise
            else:
                raise
        
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        logging.exception("Fatal error during application startup")
        sys.exit(1)


if __name__ == '__main__':
    main()
else:
    # When imported by Gunicorn, configure only if not already configured
    if not (hasattr(app, '_configured') and app._configured):
        try:
            print("🔧 Configuring app for Gunicorn import...")
            environment = os.getenv('FLASK_ENV', 'production')
            configure_app(app, environment)
            print("✅ App configured for Gunicorn")
        except Exception as e:
            print(f"⚠️ Configuration failed during Gunicorn import: {e}")
            app.logger.warning(f"Configuration failed during Gunicorn import: {e}")
            
            # Create minimal fallback routes
            @app.route('/')
            def emergency_index():
                return "GetOpinion Emergency Mode - App is running with minimal configuration"
                
            @app.route('/health')
            def emergency_health():
                return {'status': 'emergency', 'message': 'App running in emergency mode'}
    else:
        print("✅ App already configured, ready for Gunicorn")