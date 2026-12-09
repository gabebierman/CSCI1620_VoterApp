"""Coordinates the vote model and Qt view"""

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from vote_model import VoteModel
from vote_view import VoteView


class VoteController:
    """Keeps the UI and vote data working together"""

    def __init__(self, model: VoteModel, view: VoteView) -> None:
        """Set up the model and view, then fill the candidate menu"""
        self.model = model
        self.view = view
        self.view.populate_candidates(self.model.load_candidates())

    def connect_buttons(self) -> None:
        """Hook up the buttons and voter ID text field"""
        self.view.buttonSubmitVote.clicked.connect(self.vote_menu)
        self.view.buttonValidateVoterID.clicked.connect(self.validate_voter_id)
        self.view.userinputVoterID.textChanged.connect(self.voter_id_changed)

    def voter_id_changed(self) -> None:
        """Hide the old vote options and clear validation after an ID edit"""
        self.view.set_vote_options_visible(False)
        self.view.show_validation_status("")

    def validate_voter_id(self) -> None:
        """Check the voter ID and let the voter continue if it is unused"""
        self.view.set_vote_options_visible(False)
        voter_id = self.view.get_voter_id()
        if not voter_id:
            self.view.show_error("Enter a voter ID.")
            return

        if not voter_id.isascii() or not voter_id.isdecimal():
            self.view.show_error("Voter ID must contain only numbers.")
            return

        already_used = self.model.voter_id_has_voted(voter_id)

        if already_used:
            self.view.show_validation_status("Already Voted")
        else:
            self.view.show_validation_status("Ready to Vote")
            self.view.buttonSubmitVote.setEnabled(True)
            self.view.set_vote_options_visible(True)

    def vote_menu(self) -> None:
        """Submit the selected candidate vote and show the updated totals"""
        candidate_id = self.view.candidate_menu()
        if candidate_id is None:
            return
        try:
            self.model.cast_vote(candidate_id, self.view.get_voter_id())
        except ValueError as error:
            self.view.show_error(str(error))
            return
        self.show_results()

    def show_results(self) -> None:
        """Load the totals and put them in the results label"""
        vote_data = self.model.load_votes()
        self.view.display_results(vote_data)
        self.view.buttonSubmitVote.setEnabled(False)


def main():
    """Start the app, set up the MVC pieces, and exit after the window closes"""
    app = QApplication(sys.argv)

    project_folder = Path(__file__).resolve().parent
    csv_path = project_folder / "votes.csv"

    model = VoteModel(csv_path)
    model.initialize_csv()

    view = VoteView()
    controller = VoteController(model, view)
    controller.connect_buttons()

    view.show()
    sys.exit(app.exec())
