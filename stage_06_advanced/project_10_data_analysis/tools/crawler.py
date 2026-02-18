
import requests
from bs4 import BeautifulSoup
from typing import List, Dict

def crawl_github_trending(language: str = "python") -> List[Dict[str, str]]:
    """
    爬取 GitHub Trending 页面获取特定语言的热门项目。
    返回包含项目名称、Star数和描述的列表。
    """
    url = f"https://github.com/trending/{language}?since=daily"
    print(f"DEBUG: 正在爬取 {url}...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except Exception as e:
        return [{"error": f"获取页面失败: {str(e)}"}]
    
    soup = BeautifulSoup(response.text, "html.parser")
    repos = []
    
    # GitHub 结构经常变化，但通常是 <article class="Box-row">
    articles = soup.find_all("article", class_="Box-row")
    
    if not articles:
        return [{"error": "未找到项目。GitHub HTML 结构可能已更改。"}]
        
    for article in articles:
        try:
            # 项目名称 (例如 "owner/repo")
            title_tag = article.find("h2", class_="h3 lh-condensed")
            if title_tag:
                repo_name = title_tag.get_text().strip().replace("\n", "").replace(" ", "")
            else:
                repo_name = "Unknown"
                
            # 描述
            desc_tag = article.find("p", class_="col-9 color-fg-muted my-1 pr-4")
            description = desc_tag.get_text().strip() if desc_tag else "No description"
            
            # Stars (通常在 f6 text-gray div 的最后一个 span 中)
            # 结构: <div> ... <a ...> <svg> star_icon </svg> 1234 </a> ... </div>
            # 我们查找带有 star 图标的链接或页脚中的文本
            footer = article.find("div", class_="f6 color-fg-muted mt-2")
            stars = "0"
            if footer:
                # 第一个链接通常是 star 计数
                links = footer.find_all("a")
                for link in links:
                    if "stargazers" in link.get("href", ""):
                        stars = link.get_text().strip().replace(",", "")
                        break
            
            repos.append({
                "name": repo_name,
                "stars": int(stars) if stars.isdigit() else 0,
                "description": description
            })
            
        except Exception as e:
            continue
            
    return repos

if __name__ == "__main__":
    # 本地测试
    data = crawl_github_trending("python")
    print(f"找到 {len(data)} 个项目")
    if data:
        print(data[0])
