"""
Voting Management System on a Simple Blockchain
Menu-driven console application.
"""

import hashlib
import json
from datetime import datetime


# ---------------------------------------------------------------------------
# Entities
# ---------------------------------------------------------------------------
class Voter:
    def __init__(self, voter_id, name):
        self.voter_id = voter_id
        self.name = name
        self.has_voted = False


class Candidate:
    def __init__(self, candidate_id, name):
        self.candidate_id = candidate_id
        self.name = name


# ---------------------------------------------------------------------------
# Blockchain
# ---------------------------------------------------------------------------
class Block:
    def __init__(self, index, transactions, previous_hash):
        self.index = index
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transactions = transactions  # list of dicts
        self.previous_hash = previous_hash
        self.hash = self.compute_hash()

    def compute_hash(self):
        block_data = {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
        }
        block_string = json.dumps(block_data, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis = Block(0, [{"info": "Genesis Block"}], "0")
        self.chain.append(genesis)

    def get_last_block(self):
        return self.chain[-1]

    def add_vote(self, voter_id, candidate_id):
        """Record one vote as a new block (one transaction per block)."""
        transaction = {"voter_id": voter_id, "candidate_id": candidate_id}
        new_block = Block(
            index=len(self.chain),
            transactions=[transaction],
            previous_hash=self.get_last_block().hash,
        )
        self.chain.append(new_block)
        return new_block

    def is_valid(self):
        """Check every block's hash and its link to the previous block."""
        for i, block in enumerate(self.chain):
            if block.hash != block.compute_hash():
                return False, f"Block {block.index} has been tampered with (hash mismatch)."
            if i > 0 and block.previous_hash != self.chain[i - 1].hash:
                return False, f"Block {block.index} is not linked correctly to Block {i - 1}."
        return True, "Blockchain is valid."

    def print_chain(self):
        for block in self.chain:
            print("-" * 70)
            print(f"Block #{block.index}")
            print(f"Timestamp     : {block.timestamp}")
            print(f"Transactions  : {block.transactions}")
            print(f"Previous Hash : {block.previous_hash}")
            print(f"Hash          : {block.hash}")
        print("-" * 70)


# ---------------------------------------------------------------------------
# Application state
# ---------------------------------------------------------------------------
voters = {}      # voter_id -> Voter
candidates = {}  # candidate_id -> Candidate
blockchain = Blockchain()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def read_non_empty(prompt):
    value = input(prompt).strip()
    if not value:
        print("Input cannot be empty.")
        return None
    return value


# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------
def add_candidate():
    print("\n--- Add Candidate ---")
    candidate_id = read_non_empty("Enter candidate ID: ")
    if candidate_id is None:
        return
    if candidate_id in candidates:
        print(f"Error: Candidate ID '{candidate_id}' already exists.")
        return
    name = read_non_empty("Enter candidate name: ")
    if name is None:
        return
    candidates[candidate_id] = Candidate(candidate_id, name)
    print(f"Candidate '{name}' added successfully.")


def add_voter():
    print("\n--- Add Voter ---")
    voter_id = read_non_empty("Enter voter ID: ")
    if voter_id is None:
        return
    if voter_id in voters:
        print(f"Error: Voter ID '{voter_id}' already exists.")
        return
    name = read_non_empty("Enter voter name: ")
    if name is None:
        return
    voters[voter_id] = Voter(voter_id, name)
    print(f"Voter '{name}' added successfully.")


def cast_vote():
    print("\n--- Cast Vote ---")
    if not voters:
        print("Error: No voters registered yet.")
        return
    if not candidates:
        print("Error: No candidates registered yet.")
        return

    voter_id = read_non_empty("Enter your voter ID: ")
    if voter_id is None:
        return
    if voter_id not in voters:
        print("Error: Voter ID not found.")
        return
    if voters[voter_id].has_voted:
        print("Error: This voter has already voted. Double voting is not allowed.")
        return

    print("Candidates:")
    for c in candidates.values():
        print(f"  {c.candidate_id}: {c.name}")

    candidate_id = read_non_empty("Enter candidate ID to vote for: ")
    if candidate_id is None:
        return
    if candidate_id not in candidates:
        print("Error: Candidate ID not found.")
        return

    block = blockchain.add_vote(voter_id, candidate_id)
    voters[voter_id].has_voted = True
    print(f"Vote recorded in Block #{block.index}. Thank you, {voters[voter_id].name}!")


def print_blockchain():
    print("\n--- Blockchain Contents ---")
    blockchain.print_chain()


def validate_chain():
    print("\n--- Validate Chain ---")
    valid, message = blockchain.is_valid()
    print(("VALID: " if valid else "INVALID: ") + message)


# ---------------------------------------------------------------------------
# Main menu loop
# ---------------------------------------------------------------------------
def show_menu():
    print("\n===== Blockchain Voting System =====")
    print("1. Add Candidate")
    print("2. Add Voter")
    print("3. Cast Vote")
    print("4. Print Blockchain")
    print("5. Validate Chain")
    print("6. Exit")


def main():
    actions = {
        "1": add_candidate,
        "2": add_voter,
        "3": cast_vote,
        "4": print_blockchain,
        "5": validate_chain,
    }

    while True:
        show_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "6":
            print("Exiting. Goodbye!")
            break
        elif choice in actions:
            actions[choice]()
        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()