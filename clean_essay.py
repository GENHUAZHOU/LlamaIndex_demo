"""把 paul_graham_essay.txt（实为 HTML 源码）清洗成干净纯文本。"""
import re
from bs4 import BeautifulSoup

src = "data/paul_graham_essay.txt"
out = "data/paul_graham_essay.txt"

html = open(src, encoding="utf-8", errors="ignore").read()
soup = BeautifulSoup(html, "lxml")

# 去掉脚本/样式/导航等噪音
for tag in soup(["script", "style", "nav", "header", "footer", "aside", "noscript"]):
    tag.decompose()

# 优先取正文容器
article = soup.find("article") or soup.find("main") or soup.body
text = article.get_text("\n") if article else soup.get_text("\n")

lines = [l.strip() for l in text.split("\n") if l.strip()]

# 去掉 GitHub 代码视图残留的纯数字行号（整行是数字）
def is_line_number(l):
    return re.fullmatch(r"\d{1,4}", l) is not None

clean_lines = [l for l in lines if not is_line_number(l)]
clean = "\n".join(clean_lines)

with open(out, "w", encoding="utf-8") as f:
    f.write(clean)

print("清洗完成，共", len(clean_lines), "行，", len(clean), "字符")
