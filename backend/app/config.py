import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # LLM
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.anthropic.com/v1")
    LLM_MODEL_NAME: str = os.getenv("LLM_MODEL_NAME", "claude-sonnet-4-6")
    DEEPINFRA_API_KEY: str = os.getenv("DEEPINFRA_API_KEY", "")
    DEEPINFRA_BASE_URL: str = os.getenv("DEEPINFRA_BASE_URL", "https://api.deepinfra.com/v1/openai")
    DEEPINFRA_MODEL_NAME: str = os.getenv("DEEPINFRA_MODEL_NAME", "meta-llama/Meta-Llama-3.1-70B-Instruct")

    # Solana
    SOLANA_RPC_URL: str = os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
    SOLANA_WS_URL: str = os.getenv("SOLANA_WS_URL", "wss://api.mainnet-beta.solana.com")
    HELIUS_API_KEY: str = os.getenv("HELIUS_API_KEY", "")
    HELIUS_RPC_URL: str = os.getenv("HELIUS_RPC_URL", "")

    # Price data
    COINGECKO_API_KEY: str = os.getenv("COINGECKO_API_KEY", "")
    COINGECKO_BASE_URL: str = os.getenv("COINGECKO_BASE_URL", "https://api.coingecko.com/api/v3")

    # Trading
    DEFAULT_LEVERAGE: float = float(os.getenv("DEFAULT_LEVERAGE", "5.0"))
    MAX_LEVERAGE: float = float(os.getenv("MAX_LEVERAGE", "20.0"))
    MIN_POSITION_USD: float = float(os.getenv("MIN_POSITION_USD", "10.0"))
    MAX_POSITION_USD: float = float(os.getenv("MAX_POSITION_USD", "100000.0"))
    LIQUIDATION_WARN_PCT: float = float(os.getenv("LIQUIDATION_WARN_PCT", "15.0"))

    # Funding
    FUNDING_CAPTURE_THRESHOLD: float = float(os.getenv("FUNDING_CAPTURE_THRESHOLD", "0.0003"))
    FUNDING_CHECK_INTERVAL: int = int(os.getenv("FUNDING_CHECK_INTERVAL", "300"))

    # Flask
    DEBUG: bool = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    PORT: int = int(os.getenv("FLASK_PORT", "5001"))

    SUPPORTED_MARKETS: list[str] = [
        m.strip() for m in os.getenv(
            "SUPPORTED_MARKETS",
            "SOL-PERP,BTC-PERP,ETH-PERP,WIF-PERP,BONK-PERP,JUP-PERP,JTO-PERP"
        ).split(",")
    ]

    SUPPORTED_VENUES: list[str] = ["drift", "zeta", "mango"]

    @classmethod
    def validate(cls) -> None:
        if not cls.LLM_API_KEY:
            raise ValueError("LLM_API_KEY is required. Copy .env.example to .env")
