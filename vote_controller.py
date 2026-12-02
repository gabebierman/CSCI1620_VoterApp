import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from vote_model import VoteModel
from vote_view import VoteView


class VoteController:

    def __init__(self, model: VoteModel, view: VoteView):
        self.model = model
        self.view = view
        self.view.populate_candidates(self.model.load_candidates())

    def connect_buttons(self):
        self.view.buttonSubmitVote.clicked.connect(self.vote_menu)
        self.view.buttonValidateVoterID.clicked.connect(self.validate_voter_id)
        self.view.userinputVoterID.textChanged.connect(self.voter_id_changed)

    def voter_id_changed(self):
        self.view.set_vote_options_visible(False)
        self.view.show_validation_status("")

    def validate_voter_id(self):
        self.view.set_vote_options_visible(False)
        voter_id = self.view.get_voter_id()
        if not voter_id:
            self.view.show_error("Enter a voter ID.")
            return

        already_used = self.model.voter_id_has_voted(voter_id)
        
        if already_used:
            self.view.show_validation_status("Already Voted")
        else:
            self.view.show_validation_status("Ready to Vote")
            self.view.buttonSubmitVote.setEnabled(True)
            self.view.set_vote_options_visible(True)

    def vote_menu(self):
        candidate_id = self.view.candidate_menu()
        if candidate_id is None:
            return
        try:
            self.model.cast_vote(candidate_id, self.view.get_voter_id())
        except ValueError as error:
            self.view.show_error(str(error))
            return
        self.show_results()

    def show_results(self):
        vote_data = self.model.load_votes()
        self.view.display_results(vote_data)
        self.view.buttonSubmitVote.setEnabled(False)


def main():
    app = QApplication(sys.argv)

    project_folder = Path(__file__).resolve().parent
    csv_path = project_folder / "votes.csv"
    ui_path = project_folder / "gui.ui"

    model = VoteModel(csv_path)
    model.initialize_csv()

    view = VoteView(ui_path)
    controller = VoteController(model, view)
    controller.connect_buttons()

    view.show()
    sys.exit(app.exec())
