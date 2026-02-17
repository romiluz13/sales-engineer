"""Configuration management."""

from __future__ import annotations

import os
from dataclasses import dataclass

from sales_agent.utils.file_io import read_json


@dataclass
class Config:
    """Application configuration with paths and defaults."""

    data_dir: str = "data"

    @property
    def prospects_dir(self) -> str:
        return os.path.join(self.data_dir, "prospects")

    @property
    def config_dir(self) -> str:
        return os.path.join(self.data_dir, "config")

    @property
    def templates_dir(self) -> str:
        return os.path.join(self.data_dir, "templates")

    @property
    def user_prefs_path(self) -> str:
        return os.path.join(self.config_dir, "user_prefs.json")

    @property
    def product_context_path(self) -> str:
        return os.path.join(self.config_dir, "product_context.md")

    def load_user_prefs(self) -> dict:
        """Load user preferences from config file. Returns empty dict if missing."""
        return read_json(self.user_prefs_path) or {}

    def load_product_context(self) -> str:
        """Load product context markdown. Returns empty string if missing."""
        if not os.path.exists(self.product_context_path):
            return ""
        with open(self.product_context_path, "r", encoding="utf-8") as f:
            return f.read()
