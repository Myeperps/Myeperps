from dataclasses import dataclass
from typing import Optional
import httpx

from app.config import Config
from app.utils.logger import get_logger
from app.utils.retry import retry
from app.utils.rate_limiter import llm_limiter
from app.utils.helpers import trim_context

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are Myeperps Analyst — an expert on Solana perpetual markets.

You provide concise, data-driven market commentary for perpetual traders. You analyze:
- Funding rates and carry dynamics
- Open interest imbalances and regime
- Liquidation cascade risk
- Cross-venue execution quality
- Position-level risk assessment

Your tone is direct and technical. You speak like a quant with strong market intuition.
You do NOT give financial advice. This is a research tool.

Respond in this format:
REGIME: [one phrase: bullish/bearish/ranging + volatility]
THESIS: [2-3 sentences with specific data points]
FUNDING_VIEW: [one sentence on carry dynamics]
KEY_RISK: [one sentence on the main risk to watch]
CONVICTION: [0.0-1.0]"""


@dataclass
class MarketAnalysis:
    regime: str
    thesis: str
    funding_view: str
    key_risk: str
    conviction: float
    raw: str

    def to_dict(self) -> dict:
        return {
            "regime": self.regime,
            "thesis": self.thesis,
            "funding_view": self.funding_view,
            "key_risk": self.key_risk,
            "conviction": self.conviction,
        }


class LLMAnalyst:
    def __init__(self, config: type = Config):
        self._api_key = config.LLM_API_KEY
        self._base_url = config.LLM_BASE_URL.rstrip("/")
        self._model = config.LLM_MODEL_NAME
        self._http = httpx.Client(timeout=60.0)

    def close(self) -> None:
        self._http.close()

    @retry(max_attempts=3, delay=2.0)
    def analyze(self, market_summary: str, position_context: Optional[str] = None) -> MarketAnalysis:
        llm_limiter.acquire()
        msg = f"Analyze this Solana perp market data:\n\n{trim_context(market_summary)}"
        if position_context:
            msg += f"\n\nOpen positions context:\n{trim_context(position_context, max_tokens=1500)}"

        is_anthropic = "anthropic" in self._base_url
        if is_anthropic:
            payload = {"model": self._model, "max_tokens": 500, "system": SYSTEM_PROMPT,
                       "messages": [{"role": "user", "content": msg}]}
            headers = {"x-api-key": self._api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
            resp = self._http.post(f"{self._base_url}/messages", headers=headers, json=payload)
        else:
            payload = {"model": self._model, "max_tokens": 500,
                       "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": msg}]}
            headers = {"Authorization": f"Bearer {self._api_key}", "content-type": "application/json"}
            resp = self._http.post(f"{self._base_url}/chat/completions", headers=headers, json=payload)

        resp.raise_for_status()
        data = resp.json()
        raw = data["content"][0]["text"] if is_anthropic else data["choices"][0]["message"]["content"]
        return self._parse(raw)

    def _parse(self, raw: str) -> MarketAnalysis:
        lines = raw.strip().split("\n")
        regime, thesis, funding_view, key_risk, conviction = "", "", "", "", 0.5
        for line in lines:
            line = line.strip()
            if line.startswith("REGIME:"): regime = line.split(":", 1)[1].strip()
            elif line.startswith("THESIS:"): thesis = line.split(":", 1)[1].strip()
            elif line.startswith("FUNDING_VIEW:"): funding_view = line.split(":", 1)[1].strip()
            elif line.startswith("KEY_RISK:"): key_risk = line.split(":", 1)[1].strip()
            elif line.startswith("CONVICTION:"):
                try: conviction = float(line.split(":", 1)[1].strip())
                except: pass
        return MarketAnalysis(regime=regime, thesis=thesis, funding_view=funding_view,
                              key_risk=key_risk, conviction=conviction, raw=raw)
