from pydantic import BaseModel, HttpUrl
from pathlib import Path
from typing import Optional


class Config(BaseModel):
    start_url: HttpUrl
    max_pages: int = 50
    same_domain_only: bool = True
    site_root_dir: Optional[Path] = None   # for implementation mode
    output_dir: Path = Path("reports")
    logs_dir: Path = Path("logs")
    user_agent: str = "SEOAgentBot/0.1 (+https://example.com/bot)"
