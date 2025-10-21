from unittest.mock import Mock, patch


class TestSearchDoorDashHelp:
    """Tests for search_doordash_help tool."""

    @patch('src.agents.faq.tools.get_settings')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_search_constructs_correct_url(self, mock_firecrawl_class, mock_get_settings):
        """Test that search constructs the correct DoorDash help URL."""
        from src.agents.faq.tools import search_doordash_help

        mock_settings = Mock()
        mock_settings.firecrawl_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'markdown': '',
                'html': '<div class="listContent"></div>'
            }
        }

        search_doordash_help.invoke({"query": "covid help"})

        # Verify URL construction
        called_url = mock_firecrawl.scrape_url.call_args[0][0]
        assert "help.doordash.com/merchants/s/global-search/" in called_url
        assert "covid%20help" in called_url
        assert "language=en_US" in called_url

    @patch('src.agents.faq.tools.get_settings')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_search_returns_article_list(self, mock_firecrawl_class, mock_get_settings):
        """Test that search returns structured article data."""
        from src.agents.faq.tools import search_doordash_help

        mock_settings = Mock()
        mock_settings.firecrawl_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        # Mock Firecrawl response with sample HTML
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'markdown': '',
                'html': '''
                <div class="listContent">
                    <li class="kbResultStencil">
                        <a href="/merchants/s/article/covid-19" title="COVID-19 Resources">
                            <span>COVID-19 Merchant Resources</span>
                        </a>
                        <div class="resultBody">
                            <span>DoorDash COVID-19 resources for merchants...</span>
                        </div>
                    </li>
                </div>
                '''
            }
        }

        result = search_doordash_help.invoke({"query": "covid help"})

        assert "results" in result
        assert len(result["results"]) == 1
        assert result["results"][0]["title"] == "COVID-19 Merchant Resources"
        assert "/merchants/s/article/covid-19" in result["results"][0]["url"]
        assert "DoorDash COVID-19" in result["results"][0]["snippet"]

    @patch('src.agents.faq.tools.get_settings')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_search_limits_to_max_results(self, mock_firecrawl_class, mock_get_settings):
        """Test that search respects max_results parameter."""
        from src.agents.faq.tools import search_doordash_help

        mock_settings = Mock()
        mock_settings.firecrawl_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        # Mock response with 10 articles
        articles_html = ''.join([
            f'<li class="kbResultStencil"><a href="/article/{i}" title="Article {i}"><span>Title {i}</span></a></li>'
            for i in range(10)
        ])
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'markdown': '',
                'html': f'<div class="listContent">{articles_html}</div>'
            }
        }

        result = search_doordash_help.invoke({"query": "test query", "max_results": 3})

        assert len(result["results"]) == 3

    @patch('src.agents.faq.tools.get_settings')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_search_handles_no_results(self, mock_firecrawl_class, mock_get_settings):
        """Test that search handles empty results gracefully."""
        from src.agents.faq.tools import search_doordash_help

        mock_settings = Mock()
        mock_settings.firecrawl_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'markdown': '',
                'html': '<div class="listContent"></div>'
            }
        }

        result = search_doordash_help.invoke({"query": "nonexistent query"})

        assert "results" in result
        assert len(result["results"]) == 0

    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_search_handles_firecrawl_error(self, mock_firecrawl_class):
        """Test that search handles Firecrawl API errors."""
        from src.agents.faq.tools import search_doordash_help

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.side_effect = Exception("API error")

        result = search_doordash_help.invoke({"query": "test query"})

        assert "error" in result
        assert "API error" in result["error"] or "Unable to fetch" in result["error"]


class TestFetchHelpArticle:
    """Tests for fetch_help_article tool."""

    @patch('src.agents.faq.tools.get_settings')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_fetch_returns_markdown_content(self, mock_firecrawl_class, mock_get_settings):
        """Test that fetch returns clean markdown content."""
        from src.agents.faq.tools import fetch_help_article

        mock_settings = Mock()
        mock_settings.firecrawl_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'markdown': '# Article Title\n\nArticle content here.'
            }
        }

        result = fetch_help_article.invoke({"url": "/merchants/s/article/covid-19"})

        assert "# Article Title" in result
        assert "Article content" in result

    @patch('src.agents.faq.tools.get_settings')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_fetch_prepends_base_url_for_relative_paths(self, mock_firecrawl_class, mock_get_settings):
        """Test that fetch handles relative URLs correctly."""
        from src.agents.faq.tools import fetch_help_article

        mock_settings = Mock()
        mock_settings.firecrawl_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'markdown': '# Test'
            }
        }

        fetch_help_article.invoke({"url": "/merchants/s/article/test"})

        called_url = mock_firecrawl.scrape_url.call_args[0][0]
        assert called_url.startswith("https://help.doordash.com")

    @patch('src.agents.faq.tools.get_settings')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_fetch_handles_absolute_urls(self, mock_firecrawl_class, mock_get_settings):
        """Test that fetch handles absolute URLs correctly."""
        from src.agents.faq.tools import fetch_help_article

        mock_settings = Mock()
        mock_settings.firecrawl_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'markdown': '# Test'
            }
        }

        full_url = "https://help.doordash.com/merchants/s/article/test"
        fetch_help_article.invoke({"url": full_url})

        called_url = mock_firecrawl.scrape_url.call_args[0][0]
        assert called_url == full_url

    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_fetch_handles_firecrawl_error(self, mock_firecrawl_class):
        """Test that fetch handles Firecrawl API errors."""
        from src.agents.faq.tools import fetch_help_article

        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.side_effect = Exception("API error")

        result = fetch_help_article.invoke({"url": "/merchants/s/article/test"})

        assert "Error fetching article" in result or "Unable to fetch" in result
