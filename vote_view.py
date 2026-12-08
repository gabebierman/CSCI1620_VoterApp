"""Qt interface for the voter app"""

from pathlib import Path

from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow


class VoteView(QMainWindow):
    """Shows the voting form and results."""

    def __init__(self, ui_path: Path) -> None:
        """Load the UI file and keep the vote area hidden at first"""
        super().__init__()
        uic.loadUi(str(ui_path), self)
        self.set_vote_options_visible(False)

    def candidate_menu(self) -> int:
        """Return the selected candidate ID"""
        candidate_id = self.comboBoxCandidateSelection.currentData()
        return candidate_id

    def populate_candidates(self, candidates: dict[int, str]) -> None:
        """Populate candidate selection box"""
        self.comboBoxCandidateSelection.clear()
        for candidate_id, candidate in candidates.items():
            self.comboBoxCandidateSelection.addItem(candidate, candidate_id)

    def get_voter_id(self) -> str:
        """Get the ID from the field"""
        return self.userinputVoterID.text().strip()

    def set_vote_options_visible(self, visible: bool) -> None:
        """Show or hide the candidate and submit controls"""
        self.gridLayoutVote.parentWidget().setVisible(visible)

    def show_validation_status(self, message: str) -> None:
        """Display validation message in the status label"""
        self.labelValidationStatus.setText(message)

    def display_results(self, vote_data: dict[str, int]) -> None:
        """Get totals and show them in the feedback label"""
        results = "\n".join(
            f"{candidate}: {votes}" for candidate, votes in vote_data.items()
        )
        self.labelVoteFeedback.setWordWrap(True)
        self.labelVoteFeedback.setText(results)
    
    def show_error(self, message: str) -> None:
        """Show an error"""
        self.show_validation_status(message)
