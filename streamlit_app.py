import streamlit as st
from hashlib import sha256
from time import time
import json
import uuid
import pandas as pd

class Block:
    def __init__(self, index, timestamp, transaction, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.transaction = transaction
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.compute_hash()

    def compute_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "transaction": self.transaction,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return sha256(block_string.encode()).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transaction": self.transaction,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash
        }

class SimpleBlockchain:
    def __init__(self):
        self.chain = []
        genesis = Block(0, time(), {
            "product_id": "GENESIS",
            "amount": 0,
            "place": "N/A",
            "status": "Genesis",
            "payer": "N/A",
            "receiver": "N/A",
            "customer_name": None,
            "tx_id": str(uuid.uuid4())
        }, "0")
        self.chain.append(genesis)

    @property
    def last_block(self):
        return self.chain[-1]

    def add_transaction_as_block(self, transaction):
        index = len(self.chain)
        tx = dict(transaction)
        tx.setdefault("tx_id", str(uuid.uuid4()))
        tx.setdefault("product_id", "P0001")
        tx.setdefault("amount", 0)
        tx.setdefault("place", "Unknown")
        tx.setdefault("status", "Unknown")
        tx.setdefault("payer", "Unknown")
        tx.setdefault("receiver", "Unknown")
        tx.setdefault("customer_name", None)
        block = Block(index, time(), tx, self.last_block.hash)
        self.chain.append(block)
        return block

    def get_product_history(self, product_id):
        history = []
        for block in self.chain:
            tx = block.transaction
            if tx.get("product_id") == product_id:
                history.append({
                    "step": block.index,
                    "product_id": tx.get("product_id"),
                    "amount": tx.get("amount"),
                    "payer": tx.get("payer"),
                    "receiver": tx.get("receiver"),
                    "place": tx.get("place"),
                    "timestamp": block.timestamp,
                    "status": tx.get("status"),
                    "customer_name": tx.get("customer_name"),
                    "tx_id": tx.get("tx_id"),
                    "hash": block.hash
                })
        history.sort(key=lambda x: x["step"])
        return history

st.set_page_config(page_title="Blockchain Supply Chain Tracker", layout="wide")

if "blockchain" not in st.session_state:
    st.session_state.blockchain = SimpleBlockchain()

blockchain = st.session_state.blockchain

# Seed demo data
if len(blockchain.chain) == 1:
    demo_transactions = [
        {"product_id": "P12345", "amount": 200, "place": "Texas", "status": "Harvested", "payer": "Farmer A", "receiver": "Wholesaler B"},
        {"product_id": "P12345", "amount": 300, "place": "Chicago", "status": "In Transit", "payer": "Wholesaler B", "receiver": "Distributor C"},
        {"product_id": "P12345", "amount": 500, "place": "New York", "status": "Stored", "payer": "Distributor C", "receiver": "Retailer D"},
        {"product_id": "P12345", "amount": 700, "place": "New York", "status": "Delivered", "payer": "Retailer D", "receiver": "Customer E", "customer_name": "Customer E"}
    ]
    for tx in demo_transactions:
        blockchain.add_transaction_as_block(tx)

st.title("🔗 Blockchain Supply Chain Tracker")

# Sidebar for adding transactions
st.sidebar.header("Add New Transaction")
with st.sidebar.form("transaction_form"):
    product_id = st.text_input("Product ID", value="P12345")
    amount = st.number_input("Amount", min_value=0.0, step=10.0)
    place = st.text_input("Place", value="Unknown")
    status = st.selectbox("Status", ["Harvested", "In Transit", "Stored", "Delivered", "Sold"])
    payer = st.text_input("Payer (From)")
    receiver = st.text_input("Receiver (To)")
    customer_name = st.text_input("Customer Name (optional)")
    submitted = st.form_submit_button("Add Transaction")
    if submitted:
        new_tx = {
            "product_id": product_id,
            "amount": amount,
            "place": place,
            "status": status,
            "payer": payer,
            "receiver": receiver,
            "customer_name": customer_name if customer_name else None
        }
        block = blockchain.add_transaction_as_block(new_tx)
        st.sidebar.success(f"Transaction added in Block #{block.index}")

# Main tabs
tab1, tab2, tab3 = st.tabs(["📦 Product History", "⛓ Blockchain", "ℹ️ About"])

with tab1:
    st.subheader("Product Journey")
    query_id = st.text_input("Enter Product ID to Track", value="P12345")
    if query_id:
        history = blockchain.get_product_history(query_id)
        if history:
            df = pd.DataFrame(history)
            st.dataframe(df)
        else:
            st.warning("No history found for this Product ID.")

with tab2:
    st.subheader("Full Blockchain")
    chain_data = [block.to_dict() for block in blockchain.chain]
    st.json(chain_data)

with tab3:
    st.markdown("""
### How it works
- Each step in the supply chain is recorded as a transaction.
- Transactions are stored in blocks linked cryptographically.
- Enter a product ID to see the entire journey.

This demo simulates blockchain for classroom learning. In real-world scenarios, a distributed ledger like Hyperledger or Ethereum would be used.
""")
