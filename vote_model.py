"""Stores candidates, votes, and voter records in CSV files"""

import csv
from pathlib import Path

class VoteModel:
    """Handles reading and updating the app CSV data"""

    def __init__(self, csv_path: Path) -> None:
        """Set the vote and voters CSV path at initialization"""
        self.csv_path = csv_path
        self.voters_csv_path = csv_path.with_name("voters.csv")
        self.candidates = {}

    def voter_id_has_voted(self, voter_id: str) -> bool:
        """Check whether this numeric voter ID is already in the voter CSV"""
        voter_id = voter_id.strip()
        if not voter_id:
            raise ValueError("Voter ID cannot be blank.")
        if not voter_id.isascii() or not voter_id.isdecimal():
            raise ValueError("Voter ID must contain only numbers.")

        with self.voters_csv_path.open(
            mode="r", newline=""
        ) as csv_file:
            reader = csv.DictReader(csv_file)

            for row in reader:
                row_voter_id = row.get("voterID") or ""
                if row_voter_id.strip() == voter_id:
                    return True

        return False

    def initialize_csv(self) -> None:
        """Create both CSV files with header rows if they do not exist"""
        if not self.csv_path.exists():
            with self.csv_path.open(
                mode="w", newline=""
            ) as csv_file:
                writer = csv.DictWriter(
                    csv_file, fieldnames=["candidate", "votes"]
                )
                writer.writeheader()

        if not self.voters_csv_path.exists():
            with self.voters_csv_path.open(
                mode="w", newline=""
            ) as csv_file:
                writer = csv.DictWriter(
                    csv_file, fieldnames=["voterID", "vote"]
                )
                writer.writeheader()

    def load_votes(self) -> dict[str, int]:
        """Read candidate totals and handle invalid or negative values"""
        with self.csv_path.open(
            mode="r", newline=""
        ) as csv_file:
            reader = csv.DictReader(csv_file)

            vote_data = {}
            for row in reader:
                candidate = (row.get("candidate") or "").strip()

                try:
                    votes = int(row.get("votes") or "")
                except ValueError as error:
                    raise ValueError(
                        f"Invalid vote total for candidate '{candidate}'."
                    ) from error
                if votes < 0:
                    raise ValueError(
                        f"Vote total for candidate '{candidate}' cannot be negative."
                    )

                vote_data[candidate] = votes

            return vote_data

    def load_candidates(self) -> dict[int, str]:
        """Give each candidate an ID based on its row order in the CSV"""
        vote_data = self.load_votes()
        candidates = {
            candidate_id: candidate
            for candidate_id, candidate in enumerate(vote_data, start=1)
        }

        if not candidates:
            raise ValueError("votes.csv cannot be empty.")

        self.candidates = candidates
        return candidates

    def save_votes(self, vote_data: dict[str, int]) -> None:
        """Rewrite the vote CSV with the supplied candidate totals"""
        with self.csv_path.open(
            mode="w", newline=""
        ) as csv_file:
            writer = csv.DictWriter(
                csv_file, fieldnames=["candidate", "votes"]
            )
            writer.writeheader()
            for candidate, votes in vote_data.items():
                writer.writerow({"candidate": candidate, "votes": votes})

    def cast_vote(self, candidate_id: int, voter_id: str) -> None:
        """Add one tally for a candidate and record that the voter used ID"""
        if not self.candidates:
            self.load_candidates()

        voter_id = voter_id.strip()
        if not voter_id:
            raise ValueError("Voter ID cannot be blank.")
        if self.voter_id_has_voted(voter_id):
            raise ValueError("This voter ID has already voted.")

        candidate = self.candidates[candidate_id]
        vote_data = self.load_votes()
        vote_data[candidate] += 1
        self.save_votes(vote_data)

        needs_newline = False
        if self.voters_csv_path.stat().st_size:
            with self.voters_csv_path.open("rb") as csv_file:
                csv_file.seek(-1, 2)
                needs_newline = csv_file.read(1) not in (b"\r", b"\n")

        with self.voters_csv_path.open(
            mode="a", newline=""
        ) as csv_file:
            if needs_newline:
                csv_file.write("\n")
            writer = csv.writer(csv_file, lineterminator="\n")
            writer.writerow([voter_id, candidate])
