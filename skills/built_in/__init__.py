"""Built-in skills for CQA-Godhead."""

from .finance import calculate_npv, calculate_irr
from .web_search import search_web, fetch_url_content
from .code_sandbox import execute_code


def load_built_in_skills(registry):
    """将所有内置技能注册到技能注册表。"""
    registry.register(calculate_npv, domain="finance", tags=["npv", "investment"])
    registry.register(calculate_irr, domain="finance", tags=["irr", "investment"])
    registry.register(search_web, domain="web", tags=["search", "wikipedia"])
    registry.register(fetch_url_content, domain="web", tags=["fetch", "url", "scraping"])
    registry.register(execute_code, domain="code", tags=["sandbox", "execution"])
