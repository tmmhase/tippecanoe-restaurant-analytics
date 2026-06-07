"""Unit tests for application configuration."""

from app.config import Settings, get_settings


class TestSettings:
    def test_default_database_url(self):
        settings = Settings()
        assert "postgresql" in settings.database_url

    def test_cors_origins_list(self):
        settings = Settings(cors_origins="http://a.com, http://b.com")
        assert settings.cors_origins_list == ["http://a.com", "http://b.com"]

    def test_settings_cached(self):
        s1 = get_settings()
        s2 = get_settings()
        assert s1 is s2
