"""
Voting Management System on a Simple Blockchain
Menu-driven console application (based on the Module 10 lecture project).
"""

import hashlib
import time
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
# Block
# ---------------------------------------------------------------------------
class Block:
    def __init__(self, index, voter_id, vote, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.voter_id = voter_id
        self.vote = vote                      # candidate_id that was voted for
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        value = (
            str(self.index)
            + str(self.timestamp)
            + str(self.voter_id)
            + str(self.vote)
            + str(self.previous_hash)
        )
        return hashlib.sha256(value.encode()).hexdigest()


# ---------------------------------------------------------------------------
# Blockchain
# ---------------------------------------------------------------------------
class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.voters = {}       # voter_id -> Voter
        self.candidates = {}   # candidate_id -> Candidate

    def create_genesis_block(self):
        return Block(0, "Genesis", "None", "0")

    def get_latest_block(self):
        return self.chain[-1]

    # ----- admin actions -----
    def add_candidate(self, candidate_id, name):
        if candidate_id in self.candidates:
            print(f"Error: Candidate ID '{candidate_id}' already exists.")
            return False
        self.candidates[candidate_id] = Candidate(candidate_id, name)
        print(f"Candidate '{name}' added successfully.")
        return True

    def add_voter(self, voter_id, name):
        if voter_id in self.voters:
            print(f"Error: Voter ID '{voter_id}' already exists.")
            return False
        self.voters[voter_id] = Voter(voter_id, name)
        print(f"Voter '{name}' added successfully.")
        return True

    # ----- voting -----
    def cast_vote(self, voter_id, candidate_id):
        if voter_id not in self.voters:
            print("Error: Voter ID not found.")
            return False
        if candidate_id not in self.candidates:
            print("Error: Candidate not found.")
            return False
        if self.voters[voter_id].has_voted:
            print("Error: Voter already voted. Double voting is not allowed.")
            return False

        latest_block = self.get_latest_block()
        new_block = Block(len(self.chain), voter_id, candidate_id, latest_block.hash)
        self.chain.append(new_block)
        self.voters[voter_id].has_voted = True

        voter_name = self.voters[voter_id].name
        candidate_name = self.candidates[candidate_id].name
        print(f"Vote cast successfully for {candidate_name} by {voter_name} "
              f"(Block #{new_block.index}).")
        return True

    # ----- validation -----
    def is_chain_valid(self):
        # The genesis block must still match its own hash.
        if self.chain[0].hash != self.chain[0].calculate_hash():
            return False

        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            if current_block.hash != current_block.calculate_hash():
                return False
            if current_block.previous_hash != previous_block.hash:
                return False
        return True

    # ----- results -----
    def count_votes(self):
        results = {candidate_id: 0 for candidate_id in self.candidates}
        for block in self.chain[1:]:          # skip the genesis block
            if block.vote in results:
                results[block.vote] += 1
        return results

    # ----- display -----
    def print_chain(self):
        for block in self.chain:
            readable_time = datetime.fromtimestamp(block.timestamp).strftime("%Y-%m-%d %H:%M:%S")
            print("-" * 70)
            print(f"Index         : {block.index}")
            print(f"Timestamp     : {readable_time}")
            print(f"Voter ID      : {block.voter_id}")
            print(f"Vote          : {block.vote}")
            print(f"Previous Hash : {block.previous_hash}")
            print(f"Hash          : {block.hash}")
        print("-" * 70)


# ---------------------------------------------------------------------------
# Menu helpers
# ---------------------------------------------------------------------------
def read_non_empty(prompt):
    value = input(prompt).strip()
    if not value:
        print("Error: Input cannot be empty.")
        return None
    return value


def menu_add_candidate(bc):
    print("\n--- Add Candidate ---")
    candidate_id = read_non_empty("Enter candidate ID: ")
    if candidate_id is None:
        return
    if candidate_id in bc.candidates:
        print(f"Error: Candidate ID '{candidate_id}' already exists.")
        return
    name = read_non_empty("Enter candidate name: ")
    if name is None:
        return
    bc.add_candidate(candidate_id, name)


def menu_add_voter(bc):
    print("\n--- Add Voter ---")
    voter_id = read_non_empty("Enter voter ID: ")
    if voter_id is None:
        return
    if voter_id in bc.voters:
        print(f"Error: Voter ID '{voter_id}' already exists.")
        return
    name = read_non_empty("Enter voter name: ")
    if name is None:
        return
    bc.add_voter(voter_id, name)


def menu_cast_vote(bc):
    print("\n--- Cast Vote ---")
    if not bc.voters:
        print("Error: No voters registered yet.")
        return
    if not bc.candidates:
        print("Error: No candidates registered yet.")
        return

    voter_id = read_non_empty("Enter your voter ID: ")
    if voter_id is None:
        return
    if voter_id not in bc.voters:
        print("Error: Voter ID not found.")
        return
    if bc.voters[voter_id].has_voted:
        print("Error: Voter already voted. Double voting is not allowed.")
        return

    print("Candidates:")
    for c in bc.candidates.values():
        print(f"  {c.candidate_id}: {c.name}")

    candidate_id = read_non_empty("Enter candidate ID to vote for: ")
    if candidate_id is None:
        return
    bc.cast_vote(voter_id, candidate_id)


def menu_print_blockchain(bc):
    print("\n--- Blockchain Contents ---")
    bc.print_chain()

    print("\nVote counts:")
    if not bc.candidates:
        print("  (no candidates yet)")
    for candidate_id, count in bc.count_votes().items():
        print(f"  {bc.candidates[candidate_id].name} ({candidate_id}): {count}")


def menu_validate_chain(bc):
    print("\n--- Validate Chain ---")
    if bc.is_chain_valid():
        print("Blockchain valid: True")
    else:
        print("Blockchain valid: False  (the chain has been tampered with!)")


def show_menu():
    print("\n===== Blockchain Voting System =====")
    print("1. Add Candidate")
    print("2. Add Voter")
    print("3. Cast Vote")
    print("4. Print Blockchain")
    print("5. Validate Chain")
    print("6. Exit")


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def main():
    blockchain = Blockchain()
    actions = {
        "1": menu_add_candidate,
        "2": menu_add_voter,
        "3": menu_cast_vote,
        "4": menu_print_blockchain,
        "5": menu_validate_chain,
    }

    while True:
        show_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "6":
            print("Exiting. Goodbye!")
            break
        elif choice in actions:
            actions[choice](blockchain)
        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
