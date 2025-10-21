"""Tests for application settings."""

import pytest
from pydantic import ValidationError


class TestSettings:
    """Tests for Settings configuration."""

    def test_settings_loads_from_env(self, monkeypatch):
        """Settings loads from environment variables."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)
        monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
        monkeypatch.setenv("BRAINTRUST_API_KEY", "test-braintrust-key")

        from src.config.settings import Settings

        settings = Settings(_env_file=None)

        assert settings.openai_api_key == "test-openai-key"
        assert settings.braintrust_api_key == "test-braintrust-key"

    def test_settings_has_defaults(self, monkeypatch):
        """Settings has sensible defaults."""
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")

        from src.config.settings import Settings

        settings = Settings(_env_file=None)

        assert settings.project_name == "doordash-multi-agent-demo"
        assert settings.database_path.name == "restaurant_sales.db"
        assert settings.openai_model == "gpt-4o"

    def test_settings_openai_api_key_required(self, monkeypatch):
        """Settings raises error if OPENAI_API_KEY is missing."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)

        from src.config.settings import Settings

        with pytest.raises(ValidationError) as exc_info:
            Settings(_env_file=None)

        assert "openai_api_key" in str(exc_info.value).lower()

    def test_settings_braintrust_optional(self, monkeypatch):
        """Settings allows BRAINTRUST_API_KEY to be None."""
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")
        monkeypatch.delenv("BRAINTRUST_API_KEY", raising=False)

        from src.config.settings import Settings

        settings = Settings(_env_file=None)

        assert settings.braintrust_api_key is None

    def test_settings_singleton(self, monkeypatch):
        """get_settings() returns same instance."""
        from src.config.settings import get_settings

        get_settings.cache_clear()

        settings1 = get_settings()
        settings2 = get_settings()

        assert settings1 is settings2


def test_settings_has_firecrawl_api_key(monkeypatch):
    """Test that settings includes firecrawl_api_key field."""
    from src.config import get_settings

    # Clear cache to get fresh settings
    get_settings.cache_clear()

    # Set required env var
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    settings = get_settings()
    assert hasattr(settings, 'firecrawl_api_key')
    assert isinstance(settings.firecrawl_api_key, str)
