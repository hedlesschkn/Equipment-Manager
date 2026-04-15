import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # ── Core ──────────────────────────────────────────────────────────
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-change-in-production')
    BASE_URL   = os.environ.get('BASE_URL', 'http://localhost:5000')

    # ── Database ──────────────────────────────────────────────────────
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(BASE_DIR, "makerspace.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Google OAuth ──────────────────────────────────────────────────
    GOOGLE_CLIENT_ID     = os.environ.get('GOOGLE_CLIENT_ID', '')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')
    # Restrict logins to this Google Workspace domain (e.g. "brandeis.edu")
    # Leave blank to allow any Google account
    ALLOWED_DOMAIN = os.environ.get('ALLOWED_DOMAIN', '')

    # ── Mail ──────────────────────────────────────────────────────────
    MAIL_SERVER   = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT     = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS  = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', '')

    # ── App customisation ─────────────────────────────────────────────
    MAKERSPACE_NAME = os.environ.get('MAKERSPACE_NAME', 'Makerspace')
    LOAN_DEFAULT_DAYS = int(os.environ.get('LOAN_DEFAULT_DAYS', 7))

    # ── File uploads ──────────────────────────────────────────────────
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'uploads')
    QR_FOLDER     = os.path.join(BASE_DIR, 'app', 'static', 'qrcodes')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024   # 16 MB

    # ── APScheduler ───────────────────────────────────────────────────
    SCHEDULER_API_ENABLED = True


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_map = {
    'development': DevelopmentConfig,
    'production':  ProductionConfig,
    'default':     DevelopmentConfig,
}
