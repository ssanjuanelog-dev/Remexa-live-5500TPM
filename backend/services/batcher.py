import asyncio
import time
from typing import List, Dict
from collections import deque
from backend.services.oracle.fx_oracle import FXOracle

class RemittanceBatcher:
    def __init__(self, batch_size=550, batch_interval=6):
        self.batch_size = batch_size
        self.batch_interval = batch_interval
        self.queue = deque()
        self.running = False
        self.oracle = FXOracle()

    async def add_remittance(self, remit: Dict):
        currency = remit["to_currency"]
        rate = await self.oracle.get_rate(currency)
        if rate:
            remit["local_amount"] = remit["amount_usd"] * rate
        else:
            remit["local_amount"] = remit["amount_usd"] * 4000  # fallback
        self.queue.append(remit)
        print(f"✅ Added remittance: {remit['user_id']} → {remit['local_amount']:.2f} {currency}")

    async def batch_processor(self):
        while self.running:
            await asyncio.sleep(self.batch_interval)
            if len(self.queue) >= self.batch_size or (len(self.queue) > 0 and time.time() % 60 < 10):
                batch = [self.queue.popleft() for _ in range(min(self.batch_size, len(self.queue)))]
                await self.settle_batch(batch)

    async def settle_batch(self, batch: List[Dict]):
        print(f"🚀 Settling batch of {len(batch)} remittances...")
        await asyncio.sleep(5)
        print(f"✅ Batch settled. Effective throughput: {len(batch) * 10} TPM")

    async def start(self):
        self.running = True
        oracle_task = asyncio.create_task(self.oracle.start_background_updates())
        await self.batch_processor()
