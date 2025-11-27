# utils/config_loader.py

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class ConfigLoader:
    def __init__(self):
        self.SECRET_KEY = os.getenv('SECRET_KEY', 'loga_cms_default_secret')
        self.DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///logaCMS.db')
        self.UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'staticCMS/images')
        self.EXPORT_FOLDER = os.getenv('EXPORT_FOLDER', 'exports')

        # Feature toggles
        self.ENABLE_BRACKET_PREVIEW = self._to_bool(os.getenv('ENABLE_BRACKET_PREVIEW', 'True'))
        self.ENABLE_PDF_EXPORT = self._to_bool(os.getenv('ENABLE_PDF_EXPORT', 'True'))
        self.ENABLE_WORD_EXPORT = self._to_bool(os.getenv('ENABLE_WORD_EXPORT', 'False'))
        self.ENABLE_POWERPOINT_EXPORT = self._to_bool(os.getenv('ENABLE_POWERPOINT_EXPORT', 'False'))

        # Competition defaults
        self.DEFAULT_BREAK_DURATION = int(os.getenv('DEFAULT_BREAK_DURATION', 30))
        self.DEFAULT_BJJ_TIME = int(os.getenv('DEFAULT_BJJ_TIME', 360))
        self.DEFAULT_WRESTLING_ROUND = int(os.getenv('DEFAULT_WRESTLING_ROUND', 180))

        # Branding
        self.SYSTEM_NAME = os.getenv('SYSTEM_NAME', 'LOGA Competition Management System')
        self.SYSTEM_VERSION = os.getenv('SYSTEM_VERSION', 'v6.0')

    def _to_bool(self, value):
        return str(value).lower() in ['true', '1', 'yes']

    def as_dict(self):
        return self.__dict__
