"""Integration tests for FAQ agent."""

from unittest.mock import Mock, patch


class TestFAQAgent:
    """Integration tests for the FAQ agent graph."""

    def test_faq_agent_compiles(self):
        """Test that the FAQ agent graph compiles successfully."""
        from src.agents.faq import faq_agent

        assert faq_agent is not None
        assert hasattr(faq_agent, 'invoke')

    @patch('src.agents.faq.agent._get_llm')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_faq_agent_complete_flow(self, mock_firecrawl_class, mock_get_llm):
        """Test complete flow: search → fetch → synthesize."""
        from langchain_core.messages import AIMessage, HumanMessage

        from src.agents.faq import faq_agent

        # Mock Firecrawl
        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.side_effect = [
            # Search results
            {
                'data': {
                    'html': '''
                    <div class="listContent">
                        <li class="kbResultStencil">
                            <a href="/merchants/s/article/test" title="Test Article">
                                <span>Test Article</span>
                            </a>
                        </li>
                    </div>
                    ''',
                    'markdown': ''
                }
            },
            # Article content
            {
                'data': {
                    'markdown': '# Test Article\n\nThis is test content about merchant help.'
                }
            }
        ]

        # Mock LLM
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm

        # Mock LLM responses
        mock_llm.invoke.return_value = AIMessage(
            content="Based on the help articles, here's your answer with citations."
        )

        mock_llm.bind_tools.return_value.invoke.side_effect = [
            # Search call
            AIMessage(
                content="",
                tool_calls=[{
                    "name": "search_doordash_help",
                    "args": {"query": "test query"},
                    "id": "search1",
                    "type": "tool_call"
                }]
            ),
            # Fetch call
            AIMessage(
                content="",
                tool_calls=[{
                    "name": "fetch_help_article",
                    "args": {"url": "/merchants/s/article/test"},
                    "id": "fetch1",
                    "type": "tool_call"
                }]
            ),
            # No more fetches
            AIMessage(content="Ready to synthesize")
        ]

        # Invoke agent
        result = faq_agent.invoke({
            "messages": [HumanMessage(content="How do I update my hours?")]
        })

        # Verify we got messages back
        assert "messages" in result
        assert len(result["messages"]) > 0

    @patch('src.agents.faq.agent._get_llm')
    @patch('src.agents.faq.tools.FirecrawlApp')
    def test_faq_agent_handles_no_results(self, mock_firecrawl_class, mock_get_llm):
        """Test agent handles case where search returns no results."""
        from langchain_core.messages import AIMessage, HumanMessage

        from src.agents.faq import faq_agent

        # Mock empty search results
        mock_firecrawl = Mock()
        mock_firecrawl_class.return_value = mock_firecrawl
        mock_firecrawl.scrape_url.return_value = {
            'data': {
                'html': '<div class="listContent"></div>',
                'markdown': ''
            }
        }

        # Mock LLM
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm

        mock_llm.bind_tools.return_value.invoke.return_value = AIMessage(
            content="",
            tool_calls=[{
                "name": "search_doordash_help",
                "args": {"query": "nonexistent topic"},
                "id": "search1",
                "type": "tool_call"
            }]
        )

        mock_llm.invoke.return_value = AIMessage(
            content="I couldn't find specific help articles for that topic."
        )

        result = faq_agent.invoke({
            "messages": [HumanMessage(content="How do I do something impossible?")]
        })

        assert "messages" in result
