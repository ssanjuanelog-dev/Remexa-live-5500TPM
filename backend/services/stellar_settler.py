from stellar_sdk import Server, TransactionBuilder, Network, Asset
from stellar_sdk.keypair import Keypair

class StellarSettler:
    def __init__(self):
        self.server = Server("https://horizon.stellar.org")
        self.network = Network.PUBLIC_NETWORK
        # In prod: load from secure env
        self.anchor_key = Keypair.from_secret("YOUR_ANCHOR_SECRET")

    async def settle_batch(self, batch):
        """Submit one Stellar transaction with multiple payment ops"""
        base_fee = self.server.fetch_base_fee()
        account = self.server.load_account(self.anchor_key.public_key)

        transaction = TransactionBuilder(
            source_account=account,
            network_passphrase=self.network,
            base_fee=base_fee,
        )

        for remit in batch:
            # Convert to destination asset (e.g., nCOP, CLPX)
            dest_asset = Asset("nCOP", "G...")  # Anchor issuer
            transaction.append_payment_op(
                destination=remit["stellar_address"],
                asset=dest_asset,
                amount=str(remit["amount"])
            )

        transaction = transaction.build()
        transaction.sign(self.anchor_key)
        response = self.server.submit_transaction(transaction)
        return response
