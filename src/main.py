import json
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

ROOT = Path(__file__).resolve().parents[1]
CARDS_PATH = ROOT / "data" / "cards.json"

CATEGORY_COLORS = {
    "Credit Trivia": "#F79620",
    "Credit Fun Fact": "#F63226",
    "Financial Flex": "#4ABDC6",
    "Credit Wreckers": "#3A6DB2",
}

TYPE_LABELS = {
    "trivia": "TRIVIA",
    "fact": "FACT",
    "discussion": "DISCUSSION",
}


class DeckValidationError(ValueError):
    """Raised when cards.json does not match the expected structure."""


@dataclass(frozen=True)
class Card:
    category: str
    type: str
    text: str
    answer: str

    @property
    def title(self) -> str:
        return self.text.split("\n\n", 1)[0]

    @property
    def body(self) -> str:
        parts = self.text.split("\n\n", 1)
        return parts[1] if len(parts) > 1 else ""


class GameState:
    def __init__(self, players: List[str], cards: List[Card]) -> None:
        self.players = players
        self.cards = cards
        self.dealer_index = 0
        self.turn_index = 0
        self.deck: List[Card] = []
        self.discard: List[Card] = []
        self.current_card: Card | None = None
        self.card_revealed = False
        self.round_number = 0
        self.restart_round(rotate_dealer=False)

    @property
    def dealer_name(self) -> str:
        return self.players[self.dealer_index]

    @property
    def current_player(self) -> str:
        return self.players[self.turn_index]

    @property
    def deck_empty(self) -> bool:
        return not self.deck and self.current_card is None

    def restart_round(self, rotate_dealer: bool = True) -> None:
        if rotate_dealer:
            self.dealer_index = (self.dealer_index + 1) % len(self.players)
        self.turn_index = (self.dealer_index + 1) % len(self.players)
        self.deck = self.cards[:]
        random.shuffle(self.deck)
        self.discard = []
        self.current_card = None
        self.card_revealed = False
        self.round_number += 1

    def draw_card(self) -> Card | None:
        if self.current_card is not None or not self.deck:
            return None
        self.current_card = self.deck.pop(0)
        self.card_revealed = False
        return self.current_card

    def reveal_answer(self) -> None:
        if self.current_card and self.current_card.type == "trivia":
            self.card_revealed = True

    def advance_turn(self) -> None:
        if self.current_card is not None:
            self.discard.append(self.current_card)
        self.current_card = None
        self.card_revealed = False
        self.turn_index = (self.turn_index + 1) % len(self.players)


class CardFace(QFrame):
    def __init__(self) -> None:
        super().__init__()
        self._accent = QColor("#12345c")
        self._category = "Cards on the Table"
        self._type_label = "READY"
        self._title = "Start the round"
        self._body = "The player to the dealer's left flips the first card."
        self._answer = ""

        self.setObjectName("cardFace")
        self.setMinimumSize(460, 640)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(16)

        self.badge = QLabel(alignment=Qt.AlignCenter)
        self.badge.setFont(QFont("Arial", 11, QFont.Bold))

        self.category = QLabel(alignment=Qt.AlignCenter)
        self.category.setFont(QFont("Arial", 15, QFont.Bold))

        self.title = QLabel(alignment=Qt.AlignCenter)
        self.title.setWordWrap(True)
        self.title.setFont(QFont("Arial", 26, QFont.Bold))

        self.divider = QFrame()
        self.divider.setFrameShape(QFrame.HLine)
        self.divider.setFixedHeight(2)

        self.body = QLabel(alignment=Qt.AlignCenter)
        self.body.setWordWrap(True)
        self.body.setFont(QFont("Arial", 16))

        self.answer_label = QLabel("", alignment=Qt.AlignCenter)
        self.answer_label.setWordWrap(True)
        self.answer_label.setFont(QFont("Arial", 15, QFont.Bold))
        self.answer_label.hide()

        self.footer = QLabel("Cards on the Table", alignment=Qt.AlignCenter)
        self.footer.setFont(QFont("Arial", 18, QFont.Bold))

        layout.addWidget(self.badge)
        layout.addWidget(self.category)
        layout.addSpacing(4)
        layout.addWidget(self.title)
        layout.addWidget(self.divider)
        layout.addWidget(self.body)
        layout.addWidget(self.answer_label)
        layout.addStretch()
        layout.addWidget(self.footer)

        self._apply_styles()

    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(self._accent, 3, Qt.DashLine)
        painter.setPen(pen)
        painter.drawRoundedRect(self.rect().adjusted(12, 12, -12, -12), 24, 24)

    def _apply_styles(self) -> None:
        accent = self._accent.name()
        self.setStyleSheet(
            f"""
            #cardFace {{
                background: white;
                border: 4px solid {accent};
                border-radius: 26px;
            }}
            QLabel {{
                color: #12345c;
                background: transparent;
            }}
            """
        )
        self.badge.setText(self._type_label)
        self.badge.setStyleSheet(
            f"background: {accent}; color: white; padding: 8px 14px; border-radius: 14px;"
        )
        self.category.setText(self._category.upper())
        self.category.setStyleSheet(f"color: {accent};")
        self.title.setText(self._title)
        self.body.setText(self._body)
        self.divider.setStyleSheet(f"background: {accent}; border: none;")
        self.footer.setStyleSheet(f"color: {accent};")
        if self._answer:
            self.answer_label.setText(self._answer)
            self.answer_label.setStyleSheet(
                f"background: {accent}; color: white; padding: 14px; border-radius: 16px;"
            )
            self.answer_label.show()
        else:
            self.answer_label.hide()
        self.update()

    def set_message(self, title: str, body: str, accent: str = "#12345c", label: str = "READY") -> None:
        self._accent = QColor(accent)
        self._category = "Cards on the Table"
        self._type_label = label
        self._title = title
        self._body = body
        self._answer = ""
        self._apply_styles()

    def set_card(self, card: Card, show_answer: bool = False) -> None:
        self._accent = QColor(CATEGORY_COLORS.get(card.category, "#12345c"))
        self._category = card.category
        self._type_label = TYPE_LABELS.get(card.type, card.type.upper())
        self._title = card.title
        self._body = card.body or card.text
        self._answer = f"Answer: {card.answer}" if show_answer and card.answer else ""
        self._apply_styles()


class PlayerBadge(QFrame):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name
        self.setObjectName("playerBadge")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        self.name_label = QLabel(name)
        self.name_label.setFont(QFont("Arial", 13, QFont.Bold))
        self.meta_label = QLabel("")
        self.meta_label.setWordWrap(True)
        self.meta_label.setFont(QFont("Arial", 10))

        layout.addWidget(self.name_label)
        layout.addWidget(self.meta_label)
        self.update_state(False, False)

    def update_state(self, is_current: bool, is_dealer: bool) -> None:
        meta = []
        if is_dealer:
            meta.append("Dealer")
        if is_current:
            meta.append("Current turn")
        self.meta_label.setText(" • ".join(meta) if meta else "Waiting")
        background = "#e7f1fb" if is_current else "white"
        border = "#0f3a68" if is_current else "#c9d4df"
        self.setStyleSheet(
            f"#playerBadge {{background: {background}; border: 2px solid {border}; border-radius: 14px;}}"
        )


class SetupScreen(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.name_inputs: List[QLineEdit] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        title = QLabel("Cards on the Table", alignment=Qt.AlignCenter)
        title.setFont(QFont("Arial", 28, QFont.Bold))
        subtitle = QLabel(
            "Set up 2–5 players, choose names, and start a clockwise conversation game.",
            alignment=Qt.AlignCenter,
        )
        subtitle.setWordWrap(True)
        subtitle.setFont(QFont("Arial", 14))

        player_row = QHBoxLayout()
        player_label = QLabel("Players:")
        self.player_count = QSpinBox()
        self.player_count.setRange(2, 5)
        self.player_count.setValue(2)
        self.player_count.valueChanged.connect(self._refresh_inputs)
        player_row.addWidget(player_label)
        player_row.addWidget(self.player_count)
        player_row.addStretch()

        self.inputs_layout = QVBoxLayout()
        self._refresh_inputs()

        self.start_button = QPushButton("Start Game")
        self.start_button.setMinimumHeight(48)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(player_row)
        layout.addLayout(self.inputs_layout)
        layout.addStretch()
        layout.addWidget(self.start_button)

    def _refresh_inputs(self) -> None:
        while self.inputs_layout.count():
            item = self.inputs_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.name_inputs.clear()

        for index in range(self.player_count.value()):
            field = QLineEdit()
            field.setPlaceholderText(f"Player {index + 1} name")
            field.setText(f"Player {index + 1}")
            self.inputs_layout.addWidget(field)
            self.name_inputs.append(field)

    def get_players(self) -> List[str]:
        players = [field.text().strip() or field.placeholderText() for field in self.name_inputs]
        if len({name.lower() for name in players}) != len(players):
            raise ValueError("Player names must be unique.")
        return players


class GameScreen(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.state: GameState | None = None
        self.player_badges: List[PlayerBadge] = []

        outer = QGridLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setHorizontalSpacing(24)
        outer.setVerticalSpacing(18)

        top_bar = QFrame()
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(16, 12, 16, 12)
        top_layout.setSpacing(18)
        self.round_label = QLabel()
        self.turn_label = QLabel()
        self.deck_label = QLabel()
        for label in (self.round_label, self.turn_label, self.deck_label):
            label.setFont(QFont("Arial", 13, QFont.Bold))
            top_layout.addWidget(label)
        top_layout.addStretch()

        self.card_face = CardFace()

        self.instructions = QLabel()
        self.instructions.setWordWrap(True)
        self.instructions.setObjectName("infoPanel")

        controls = QFrame()
        controls_layout = QVBoxLayout(controls)
        controls_layout.setContentsMargins(16, 16, 16, 16)
        controls_layout.setSpacing(10)

        self.flip_button = QPushButton("Flip Card")
        self.reveal_button = QPushButton("Reveal Answer")
        self.next_turn_button = QPushButton("Next Turn")
        self.restart_button = QPushButton("Restart Round")
        self.new_game_button = QPushButton("New Players")

        for button in (
            self.flip_button,
            self.reveal_button,
            self.next_turn_button,
            self.restart_button,
            self.new_game_button,
        ):
            button.setMinimumHeight(44)
            controls_layout.addWidget(button)
        controls_layout.addStretch()

        players_panel = QFrame()
        players_layout = QVBoxLayout(players_panel)
        players_layout.setContentsMargins(16, 16, 16, 16)
        players_layout.setSpacing(10)
        players_layout.addWidget(QLabel("Players", font=QFont("Arial", 16, QFont.Bold)))
        self.players_container = QWidget()
        self.players_list_layout = QVBoxLayout(self.players_container)
        self.players_list_layout.setContentsMargins(0, 0, 0, 0)
        self.players_list_layout.setSpacing(8)
        players_layout.addWidget(self.players_container)
        players_layout.addStretch()

        rules_scroll = QScrollArea()
        rules_scroll.setWidgetResizable(True)
        rules_body = QWidget()
        rules_layout = QVBoxLayout(rules_body)
        rules_layout.setContentsMargins(12, 12, 12, 12)
        rules_layout.setSpacing(10)
        rules_layout.addWidget(QLabel("How to play", font=QFont("Arial", 16, QFont.Bold)))
        for text in [
            "Dealer starts as Player 1. The first turn belongs to the player on the dealer's left.",
            "Flip a card, read it aloud, and keep answers hidden for trivia until Reveal Answer is used.",
            "After the card is done, use Next Turn to move clockwise.",
            "Restart Round reshuffles the deck and rotates the dealer to the next player.",
            "New Players returns to the setup screen without changing the card data.",
        ]:
            label = QLabel(f"• {text}")
            label.setWordWrap(True)
            rules_layout.addWidget(label)
        rules_layout.addStretch()
        rules_scroll.setWidget(rules_body)

        outer.addWidget(top_bar, 0, 0, 1, 3)
        outer.addWidget(players_panel, 1, 0)
        outer.addWidget(self.card_face, 1, 1)
        outer.addWidget(controls, 1, 2)
        outer.addWidget(self.instructions, 2, 0)
        outer.addWidget(rules_scroll, 2, 1, 1, 2)
        outer.setColumnStretch(0, 1)
        outer.setColumnStretch(1, 2)
        outer.setColumnStretch(2, 1)

    def bind_state(self, state: GameState) -> None:
        self.state = state
        self._build_player_badges()
        self._refresh()

    def _build_player_badges(self) -> None:
        while self.players_list_layout.count():
            item = self.players_list_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.player_badges.clear()

        if self.state is None:
            return

        for player in self.state.players:
            badge = PlayerBadge(player)
            self.players_list_layout.addWidget(badge)
            self.player_badges.append(badge)
        self.players_list_layout.addStretch()

    def _refresh(self) -> None:
        if self.state is None:
            return

        self.round_label.setText(f"Round {self.state.round_number}")
        self.turn_label.setText(f"Dealer: {self.state.dealer_name} | Current player: {self.state.current_player}")
        self.deck_label.setText(f"Deck: {len(self.state.deck)} remaining | Discard: {len(self.state.discard)}")

        for index, badge in enumerate(self.player_badges):
            badge.update_state(index == self.state.turn_index, index == self.state.dealer_index)

        current_card = self.state.current_card
        if current_card is None:
            if self.state.deck_empty:
                self.card_face.set_message(
                    "Deck complete",
                    "Every card has been played. Restart the round to reshuffle and rotate the dealer, or return to setup for new players.",
                    accent="#12345c",
                    label="FINISHED",
                )
                self.instructions.setText(
                    "The deck is empty. Choose Restart Round to continue with the next dealer, or New Players to return to setup."
                )
            else:
                self.card_face.set_message(
                    "Flip the next card",
                    f"{self.state.current_player} draws now. Trivia answers stay hidden until Reveal Answer is pressed.",
                    accent="#12345c",
                    label="READY",
                )
                self.instructions.setText(
                    f"It is {self.state.current_player}'s turn. Flip one card and read it aloud to the group."
                )
        else:
            self.card_face.set_card(current_card, self.state.card_revealed)
            if current_card.type == "trivia" and not self.state.card_revealed:
                self.instructions.setText(
                    "Trivia card in play: let everyone guess first, then use Reveal Answer."
                )
            elif current_card.type == "trivia":
                self.instructions.setText(
                    "The trivia answer is revealed. Discuss briefly, then use Next Turn to continue clockwise."
                )
            else:
                self.instructions.setText(
                    "Read the card aloud, discuss it with the group, then press Next Turn to continue clockwise."
                )

        self.reveal_button.setVisible(bool(current_card and current_card.type == "trivia"))
        self.reveal_button.setEnabled(bool(current_card and current_card.type == "trivia" and not self.state.card_revealed))
        self.flip_button.setEnabled(current_card is None and not self.state.deck_empty)
        self.next_turn_button.setEnabled(current_card is not None)
        self.restart_button.setEnabled(True)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Cards on the Table")
        self.resize(1400, 900)

        self.cards = load_cards()
        self.state: GameState | None = None

        self.stack = QStackedWidget()
        self.setup_screen = SetupScreen()
        self.game_screen = GameScreen()
        self.stack.addWidget(self.setup_screen)
        self.stack.addWidget(self.game_screen)
        self.setCentralWidget(self.stack)

        self.setup_screen.start_button.clicked.connect(self.start_game)
        self.game_screen.flip_button.clicked.connect(self.flip_card)
        self.game_screen.reveal_button.clicked.connect(self.reveal_answer)
        self.game_screen.next_turn_button.clicked.connect(self.next_turn)
        self.game_screen.restart_button.clicked.connect(self.restart_round)
        self.game_screen.new_game_button.clicked.connect(self.return_to_setup)

        self._apply_style()

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QWidget {
                background: #f4f7fb;
                color: #10233d;
                font-size: 14px;
            }
            QPushButton {
                background: #0f3a68;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 14px;
                font-weight: 700;
            }
            QPushButton:disabled {
                background: #b7c4d3;
            }
            QLineEdit, QSpinBox, QScrollArea, QFrame {
                background: white;
                border: 1px solid #c9d4df;
                border-radius: 12px;
                padding: 8px;
            }
            QLabel#infoPanel {
                background: white;
                border: 1px solid #c9d4df;
                border-radius: 14px;
                padding: 16px;
            }
            """
        )

    def start_game(self) -> None:
        try:
            players = self.setup_screen.get_players()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid setup", str(exc))
            return

        self.state = GameState(players, self.cards)
        self.game_screen.bind_state(self.state)
        self.stack.setCurrentWidget(self.game_screen)

    def flip_card(self) -> None:
        if self.state is None:
            return
        card = self.state.draw_card()
        if card is None and not self.state.deck:
            QMessageBox.information(self, "Deck empty", "No cards remain in the deck.")
        self.game_screen._refresh()

    def reveal_answer(self) -> None:
        if self.state is None:
            return
        self.state.reveal_answer()
        self.game_screen._refresh()

    def next_turn(self) -> None:
        if self.state is None:
            return
        self.state.advance_turn()
        self.game_screen._refresh()

    def restart_round(self) -> None:
        if self.state is None:
            return
        self.state.restart_round(rotate_dealer=True)
        self.game_screen.bind_state(self.state)

    def return_to_setup(self) -> None:
        if self.state is not None and self.stack.currentWidget() is self.game_screen:
            response = QMessageBox.question(
                self,
                "Return to setup",
                "Return to the player setup screen? The current round will be cleared.",
            )
            if response != QMessageBox.Yes:
                return
        self.state = None
        self.stack.setCurrentWidget(self.setup_screen)


def load_cards() -> List[Card]:
    raw_cards = json.loads(CARDS_PATH.read_text())
    if not isinstance(raw_cards, list) or not raw_cards:
        raise DeckValidationError("cards.json must contain a non-empty list of cards.")

    cards: List[Card] = []
    seen_texts: set[str] = set()
    for index, record in enumerate(raw_cards, start=1):
        required = {"category", "type", "text", "answer"}
        if set(record) != required:
            raise DeckValidationError(f"Card {index} must contain exactly {sorted(required)}.")

        card = Card(**record)
        if card.category not in CATEGORY_COLORS:
            raise DeckValidationError(f"Card {index} has unexpected category: {card.category}")
        if card.type not in TYPE_LABELS:
            raise DeckValidationError(f"Card {index} has unexpected type: {card.type}")
        if not card.text.strip():
            raise DeckValidationError(f"Card {index} must have text.")
        if card.type == "trivia" and not card.answer.strip():
            raise DeckValidationError(f"Trivia card {index} must include an answer.")
        if card.text in seen_texts:
            raise DeckValidationError(f"Duplicate card text detected at card {index}: {card.title}")
        seen_texts.add(card.text)
        cards.append(card)

    return cards


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
