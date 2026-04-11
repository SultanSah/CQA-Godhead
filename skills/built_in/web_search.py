"""
🌌 CQA-Godhead — 内置技能: 联网搜索 (Web Search)

Wikipedia API 搜索 + URL 纯文本抓取。

Copyright (c) 2026 Taixu Chaos Limited / Sultan Sah.
"""

import json
import urllib.request
import urllib.parse
import urllib.error


def search_web(query: str, max_results: int = 5) -> str:
    """搜索全球开放知识图谱 (Wikipedia API)。
    query: 搜索关键词。
    max_results: 最大返回结果数。
    """
    try:
        encoded = urllib.parse.quote(query)
        url = f"https://en.wikipedia.org/w/api.php?action=opensearch&search={encoded}&limit={max_results}&format=json"

        req = urllib.request.Request(url, headers={"User-Agent": "CQA-Godhead/2.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        results = []
        if len(data) >= 4:
            for title, desc, link in zip(data[1], data[2], data[3]):
                results.append({"title": title, "description": desc, "url": link})

        return json.dumps({
            "status": "success",
            "query": query,
            "results": results,
            "count": len(results),
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)


def fetch_url_content(url: str, max_chars: int = 5000) -> str:
    """读取指定 URL 的网页纯文本内容用于分析。
    url: 目标网页地址。
    max_chars: 最大返回字符数。
    """
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CQA-Godhead/2.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")

        # 简单清理 HTML 标签
        import re
        text = re.sub(r"<script[^>]*>.*?</script>", "", raw, flags=re.DOTALL)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()

        return json.dumps({
            "status": "success",
            "url": url,
            "content": text[:max_chars],
            "total_chars": len(text),
            "truncated": len(text) > max_chars,
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "url": url, "message": str(e)}, ensure_ascii=False)
