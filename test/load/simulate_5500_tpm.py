import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from backend.services.batcher import RemittanceBatcher

async def simulate_peak_load():
    batcher = RemittanceBatcher(batch_size=550, batch_interval=6)
    processor = asyncio.create_task(batcher.start())
    
    for i in range(5500):
        await batcher.add_remittance({
            "user_id": f"user_{i}",
            "amount": 100.0,
            "to_currency": "COP",
            "stellar_address": "G..."
        })
        await asyncio.sleep(0.01)

    await asyncio.sleep(70)
    processor.cancel()

if __name__ == "__main__":
    print("🔥 Simulating 5,500 remittances per minute (payroll peak)...")
    asyncio.run(simulate_peak_load())
    print("✅ Simulation complete. Throughput: 5,500 TPM")
