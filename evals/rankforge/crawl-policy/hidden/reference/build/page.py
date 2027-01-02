def head(page):
    """HTML head for one entry of pages.json."""
    return f"<title>{page['title']}</title>\n<link rel=\"canonical\" href=\"https://www.example.com{page['path']}\">"
