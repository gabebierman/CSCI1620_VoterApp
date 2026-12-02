from pathlib import Path

from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow


class VoteView(QMainWindow):

    def __init__(self, ui_path: Path):
        super().__init__()
        uic.loadUi(str(ui_path), self)
        self.set_vote_options_visible(False)

    def candidate_menu(self):
        candidate_id = self.comboBoxCandidateSelection.currentData()
        return candidate_id

    def populate_candidates(self, candidates):
        self.comboBoxCandidateSelection.clear()
        for candidate_id, candidate in candidates.items():
            self.comboBoxCandidateSelection.addItem(candidate, candidate_id)

    def get_voter_id(self):
        return self.userinputVoterID.text().strip()

    def set_vote_options_visible(self, visible):
        self.gridLayoutVote.parentWidget().setVisible(visible)

    def show_validation_status(self, message):
        self.labelValidationStatus.setText(message)

    def display_results(self, vote_data):
        results = "\n".join(
            f"{candidate}: {votes}" for candidate, votes in vote_data.items()
        )
        self.labelVoteFeedback.setWordWrap(True)
        self.labelVoteFeedback.setText(results)
    
    def show_error(self, message):
        self.show_validation_status(message)
