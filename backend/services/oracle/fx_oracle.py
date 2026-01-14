import asyncio
import aiohttp
import time
import json
import os
from typing import Dict, Optional

class FXOracle:
    def __init__(self):
        self.rates: Dict[str, float] = {}
        self.last_update: float = 0
        self.data_file = "fx_cache.json"
        self._load_cache()

    def _load_cache(self):
        """Load last known rates from disk (survives restarts)"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    data = json.load(f)
                    self.rates = data.get("rates", {})
                    self.last_update = data.get("last_update", 0)
            except Exception:
                pass

    def _save_cache(self):
        """Save current rates to disk"""
        try:
            with open(self.data_file, "w") as f:
                json.dump({
                    "rates": self.rates,
                    "last_update": self.last_update
                }, f)
        except Exception:
            pass

    async def fetch_cop_rate(self, session) -> Optional[float]:
        try:
            url = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"
            payload = {
                "fiat": "COP",
                "page": 1,
                "rows": 1,
                "tradeType": "SELL",
                "asset": "USDT"
            }
            async with session.post(url, json=payload, timeout=5) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data["data"]:
                        return float(data["data"][0]["adv"]["price"])
        except Exception:
            pass
        return None

    async def fetch_ves_rate(self, session) -> Optional[float]:
        # Try EnParalelo first
        try:
            async with session.get("https://api.enparalelo.com.ve/api/latest.json", timeout=5) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return float(data["USD"]["digital"])
        except Exception:
            pass
        return None

    async def fetch_clp_rate(self, session) -> Optional[float]:
        try:
            async with session.get("https://mindicador.cl/api/dolar", timeout=5) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data["serie"]:
                        return float(data["serie"][0]["valor"])
        except Exception:
            pass
        return None

    async def update_rates(self):
        async with aiohttp.ClientSession() as session:
            cop = await self.fetch_cop_rate(session)
            ves = await self.fetch_ves_rate(session)
            clp = await self.fetch_clp_rate(session)

            # Update only if we get fresh data
            if cop: 
                self.rates["COP"] = cop
            if ves: 
                self.rates["VES"] = ves
            if clp: 
                self.rates["CLP"] = clp

            # Emergency fallbacks (manual baselines - updated weekly by ops team)
            EMERGENCY_FALLBACKS = {
                "COP": 4150.0,   # Conservative estimate
                "VES": 39.0,     # Based on latest verified P2P
                "CLP": 950.0
            }

            # Apply fallbacks if no data in last 24 hours
            now = time.time()
            for currency in ["COP", "VES", "CLP"]:
                last_age = now - self.last_update
                if currency not in self.rates or last_age > 86400:  # 24h
                    self.rates[currency] = EMERGENCY_FALLBACKS[currency]
                    print(f"⚠️  Using emergency fallback for {currency}: {EMERGENCY_FALLBACKS[currency]}")

            self.last_update = time.time()
            self._save_cache()
            print(f"✅ FX rates active: {self.rates}")

    async def get_rate(self, currency: str) -> Optional[float]:
        if time.time() - self.last_update > 60:
            await self.update_rates()
        return self.rates.get(currency)

    async def start_background_updates(self):
        while True:
            await self.update_rates()
            await asyncio.sleep(30)
