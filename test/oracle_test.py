import sys
import os
# Add the project root to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import asyncio
from backend.services.oracle.fx_oracle import FXOracle

async def test_oracle():
    oracle = FXOracle()
    await oracle.update_rates()
    print("COP rate:", oracle.rates.get("COP"))
    print("CLP rate:", oracle.rates.get("CLP"))
    print("VES rate:", oracle.rates.get("VES"))

if __name__ == "__main__":
    asyncio.run(test_oracle())
