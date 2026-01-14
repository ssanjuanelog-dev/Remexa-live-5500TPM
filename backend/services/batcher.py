import asyncio
import time
from typing import List, Dict
from collections import deque

class RemittanceBatcher:
    def __init__(self, batch_size=550, batch_interval=6):
        self.batch_size = batch_size          # 550 tx per batch
        self.batch_interval = batch_interval  # seconds
        self.queue = deque()
        self.running = False

    async def add_remittance(self, remit: Dict):
        """Add user remittance to queue (off-chain)"""
        self.queue.append(remit)
        print(f"✅ Added remittance: {remit['user_id']} → {remit['amount']} {remit['to_currency']}")

    async def batch_processor(self):
        """Process batches every 6 seconds"""
        while self.running:
            await asyncio.sleep(self.batch_interval)
            if len(self.queue) >= self.batch_size or (len(self.queue) > 0 and time.time() % 60 < 10):
                batch = [self.queue.popleft() for _ in range(min(self.batch_size, len(self.queue)))]
                await self.settle_batch(batch)

    async def settle_batch(self, batch: List[Dict]):
        """Send batch to Stellar settler"""
        print(f"🚀 Settling batch of {len(batch)} remittances on Stellar...")
        # In production: call stellar_settler.settle(batch)
        # Simulate 5-second finality
        await asyncio.sleep(5)
        print(f"✅ Batch settled. Effective throughput: {len(batch) * 10} TPM")

    async def start(self):
        self.running = True
        await self.batch_processor()
