"""Markdown渲染工具 - 将Markdown转换为带样式的HTML"""
import markdown

_CSS = """
<style>
body {
    font-family: "Microsoft YaHei", "微软雅黑", "PingFang SC", sans-serif;
    font-size: 20px;
    line-height: 2;
    color: #1E293B;
    padding: 8px;
}
h1, h2, h3, h4 {
    font-family: "KaiTi", "楷体", "Microsoft YaHei", serif;
    color: #2563EB;
    margin: 20px 0 12px 0;
    font-weight: 600;
}
h1 { font-size: 30px; border-bottom: 2px solid #E2E8F0; padding-bottom: 8px; }
h2 { font-size: 26px; }
h3 { font-size: 23px; }
h4 { font-size: 21px; }
p { margin: 10px 0; }
strong { color: #1E40AF; }
em { color: #64748B; }
ul, ol { padding-left: 32px; margin: 10px 0; }
li { margin: 6px 0; }
blockquote {
    border-left: 4px solid #2563EB;
    margin: 14px 0;
    padding: 12px 20px;
    background-color: #F8FAFC;
    color: #475569;
    border-radius: 0 8px 8px 0;
    font-size: 20px;
}
code {
    background-color: #F1F5F9;
    padding: 3px 8px;
    border-radius: 4px;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 18px;
    color: #E11D48;
}
pre {
    background-color: #1E293B;
    color: #E2E8F0;
    padding: 16px;
    border-radius: 8px;
    overflow-x: auto;
}
pre code {
    background: none;
    color: #E2E8F0;
    padding: 0;
    font-size: 18px;
}
table {
    border-collapse: collapse;
    width: 100%;
    margin: 14px 0;
}
th, td {
    border: 1px solid #E2E8F0;
    padding: 12px 16px;
    text-align: left;
    font-size: 18px;
}
th {
    background-color: #F1F5F9;
    font-weight: 600;
    color: #2563EB;
    font-family: "KaiTi", "楷体", serif;
    font-size: 20px;
}
tr:nth-child(even) { background-color: #F8FAFC; }
hr {
    border: none;
    border-top: 1px solid #E2E8F0;
    margin: 20px 0;
}
a { color: #2563EB; text-decoration: none; }
a:hover { text-decoration: underline; }
</style>
"""


def md_to_html(text: str) -> str:
    """将Markdown文本转换为带CSS样式的HTML"""
    if not text:
        return ""
    html = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "codehilite", "toc"],
        extension_configs={"codehilite": {"css_class": "highlight"}}
    )
    return _CSS + html


def render_markdown_to_browser(browser, text: str):
    """将Markdown渲染到QTextBrowser"""
    html = md_to_html(text)
    browser.setHtml(html)
