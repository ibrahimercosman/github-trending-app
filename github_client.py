import httpx
from bs4 import BeautifulSoup

TRENDING_URL = "https://github.com/trending?since=weekly"

def get_trending_repositories():
    response = httpx.get(TRENDING_URL)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    repositories = soup.select("article.Box-row")

    results = []
    for repository in repositories:
        link = repository.select_one("h2 a")
        if link is None:
            continue
        href = link.get("href")
        if href is None or href == "": 
            continue
        parts = href.strip("/").split("/")
        if len(parts) != 2:
            continue
        owner = parts[0]
        repo_name = parts[1]
        github_url = f"https://github.com{href}"       
        stars_element = repository.select_one('a[href$="/stargazers"]') 
        if stars_element is None:
            continue
        stars_text = stars_element.get_text(strip=True)
        try:
            stars = int(stars_text.replace(",", ""))
        except ValueError:
            continue
        repo_data = {
            "owner": owner,
            "repo_name": repo_name,
            "github_url": github_url,
            "stars": stars
        }
        results.append(repo_data)
    
    if not results:
        raise ValueError("No trending repositories could be parsed")

    return results    