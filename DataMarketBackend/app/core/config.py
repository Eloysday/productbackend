import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./fastapi.db")
    API_V1_STR: str = "/api"
    PROJECT_NAME: str = "FastUMI API"
    # 商城图片 / 视频 CDN 基础 URL：商品图字段只存文件名，序列化时拼前缀
    CDN_BASE_URL: str = os.getenv(
        "CDN_BASE_URL",
        "https://data-market-qa.tos-cn-beijing.volces.com/",
    )

settings = Settings()
