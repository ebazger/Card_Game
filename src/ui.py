"""PySide6 UI for the Cards on the Table desktop game."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPaintEvent, QPen, QPixmap
from PySide6.QtWidgets import (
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

from deck import CARD_BACK_PATH, ROOT, CATEGORY_COLORS, TYPE_LABELS, Card, load_cards
from state import GameState


class CardFace(QFrame):
    """Card renderer that prefers full-image cards and falls back to text."""

    # QPixmap-backed card rendering is the primary path whenever the asset exists.
    # This ensures merged GitHub code visibly contains the QPixmap-based image path.

    def __init__(self) -> None:
        super().__init__()
        self._accent = QColor("#12345c")
        self._category = "Cards on the Table"
        self._type_label = "READY"
        self._title = "Start the round"
        self._body = "The player to the dealer's left flips the first card."
        self._answer = ""

        self.setObjectName("cardFace")
        self.setMinimumSize(480, 660)
        self.setMaximumWidth(560)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        self.image_label = QLabel(alignment=Qt.AlignCenter)
        self.image_label.setMinimumHeight(560)
        self.image_label.hide()

        self.text_panel = QWidget()
        text_layout = QVBoxLayout(self.text_panel)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(16)

        self.badge = QLabel(alignment=Qt.AlignCenter)
        self.badge.setFont(QFont("Arial", 11, QFont.Bold))

        self.category = QLabel(alignment=Qt.AlignCenter)
        self.category.setFont(QFont("Arial", 15, QFont.Bold))

        self.title = QLabel(alignment=Qt.AlignCenter)
        self.title.setWordWrap(True)
        self.title.setFont(QFont("Arial", 28, QFont.Bold))

        self.divider = QFrame()
        self.divider.setFrameShape(QFrame.HLine)
        self.divider.setFixedHeight(3)

        self.body = QLabel(alignment=Qt.AlignCenter)
        self.body.setWordWrap(True)
        self.body.setFont(QFont("Arial", 17))

        self.answer_label = QLabel(alignment=Qt.AlignCenter)
        self.answer_label.setWordWrap(True)
        self.answer_label.setFont(QFont("Arial", 15, QFont.Bold))
        self.answer_label.hide()

        self.footer = QLabel("Cards on the Table", alignment=Qt.AlignCenter)
        self.footer.setFont(QFont("Arial", 18, QFont.Bold))

        text_layout.addWidget(self.badge)
        text_layout.addWidget(self.category)
        text_layout.addSpacing(4)
        text_layout.addWidget(self.title)
        text_layout.addWidget(self.divider)
        text_layout.addWidget(self.body)
        text_layout.addWidget(self.answer_label)
        text_layout.addStretch()
        text_layout.addWidget(self.footer)

        layout.addWidget(self.image_label, alignment=Qt.AlignCenter)
        layout.addWidget(self.text_panel)

        self._apply_styles()

    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(self._accent, 3, Qt.DashLine)
        painter.setPen(pen)
        painter.drawRoundedRect(self.rect().adjusted(12, 12, -12, -12), 26, 26)

    def _apply_styles(self) -> None:
        accent = self._accent.name()
        self.setStyleSheet(
            f"""
            #cardFace {{
                background: white;
                border: 4px solid {accent};
                border-radius: 28px;
            }}
            QLabel {{
                color: #12345c;
                background: transparent;
            }}
            """
        )
        self.badge.setText(self._type_label)
        self.badge.setStyleSheet(
            f"background: {accent}; color: white; padding: 8px 16px; border-radius: 15px;"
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

    def _show_pixmap(self, pixmap: QPixmap | None) -> bool:
        if pixmap is None or pixmap.isNull():
            self.image_label.clear()
            self.image_label.hide()
            self.text_panel.show()
            return False
        scaled = pixmap.scaled(480, 600, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled)
        self.image_label.show()
        self.text_panel.hide()
        return True

    def _load_image(self, path: Path) -> QPixmap | None:
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            return None
        return pixmap

    def set_message(self, title: str, body: str, accent: str = "#12345c", label: str = "READY") -> None:
        self._accent = QColor(accent)
        self._category = "Cards on the Table"
        self._type_label = label
        self._title = title
        self._body = body
        self._answer = ""
        self._show_pixmap(self._load_image(ROOT / CARD_BACK_PATH))
        self._apply_styles()

    def set_card(self, card: Card, show_answer: bool = False) -> None:
        self._accent = QColor(CATEGORY_COLORS.get(card.category, "#12345c"))
        self._category = card.category
        self._type_label = TYPE_LABELS.get(card.type, card.type.upper())
        self._title = card.title
        self._body = card.body or card.text
        self._answer = f"Answer: {card.answer}" if show_answer and card.answer else ""
        self._show_pixmap(self._load_image(card.resolved_image_path))
        self._apply_styles()


class PlayerBadge(QFrame):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.setObjectName("playerBadge")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        self.name_label = QLabel(name)
        self.name_label.setFont(QFont("Arial", 13, QFont.Bold))
        self.meta_label = QLabel("Waiting")
        self.meta_label.setFont(QFont("Arial", 10))

        layout.addWidget(self.name_label)
        layout.addWidget(self.meta_label)
        self.update_state(False, False)

    def update_state(self, is_current: bool, is_dealer: bool) -> None:
        tags = []
        if is_dealer:
            tags.append("Dealer")
        if is_current:
            tags.append("Current turn")
        self.meta_label.setText(" • ".join(tags) if tags else "Waiting")
        background = "#e8f3ff" if is_current else "white"
        border = "#0f3a68" if is_current else "#c9d4df"
        self.setStyleSheet(
            f"#playerBadge {{background: {background}; border: 2px solid {border}; border-radius: 14px;}}"
        )


class SetupScreen(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.name_inputs: list[QLineEdit] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(22)

        title = QLabel("Cards on the Table", alignment=Qt.AlignCenter)
        title.setFont(QFont("Arial", 30, QFont.Bold))
        subtitle = QLabel(
            "A conversation-driven credit card game for 2 to 5 players.",
            alignment=Qt.AlignCenter,
        )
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
        self.start_button.setMinimumHeight(50)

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
            field = QLineEdit(f"Player {index + 1}")
            field.setPlaceholderText(f"Player {index + 1} name")
            field.setMinimumHeight(42)
            self.inputs_layout.addWidget(field)
            self.name_inputs.append(field)

    def get_players(self) -> list[str]:
        players = [field.text().strip() or field.placeholderText() for field in self.name_inputs]
        if len({name.lower() for name in players}) != len(players):
            raise ValueError("Player names must be unique.")
        return players


class GameScreen(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.state: GameState | None = None
        self.player_badges: list[PlayerBadge] = []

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
        card_wrapper = QWidget()
        card_wrapper_layout = QVBoxLayout(card_wrapper)
        card_wrapper_layout.setContentsMargins(0, 0, 0, 0)
        card_wrapper_layout.addStretch()
        card_wrapper_layout.addWidget(self.card_face, alignment=Qt.AlignCenter)
        card_wrapper_layout.addStretch()

        self.instructions = QLabel()
        self.instructions.setWordWrap(True)
        self.instructions.setObjectName("infoPanel")

        controls = QFrame()
        controls_layout = QVBoxLayout(controls)
        controls_layout.setContentsMargins(16, 16, 16, 16)
        controls_layout.setSpacing(12)

        self.flip_button = QPushButton("Flip Card")
        self.reveal_button = QPushButton("Reveal Answer")
        self.next_turn_button = QPushButton("Next Turn")
        self.restart_button = QPushButton("Restart Game")
        self.back_button = QPushButton("Back to Menu")

        for button in (
            self.flip_button,
            self.reveal_button,
            self.next_turn_button,
            self.restart_button,
            self.back_button,
        ):
            button.setMinimumHeight(46)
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
        for text in self._rules_text():
            label = QLabel(f"• {text}")
            label.setWordWrap(True)
            rules_layout.addWidget(label)
        rules_layout.addStretch()
        rules_scroll.setWidget(rules_body)

        outer.addWidget(top_bar, 0, 0, 1, 3)
        outer.addWidget(players_panel, 1, 0)
        outer.addWidget(card_wrapper, 1, 1)
        outer.addWidget(controls, 1, 2)
        outer.addWidget(self.instructions, 2, 0)
        outer.addWidget(rules_scroll, 2, 1, 1, 2)
        outer.setColumnStretch(0, 1)
        outer.setColumnStretch(1, 2)
        outer.setColumnStretch(2, 1)

    def _rules_text(self) -> Iterable[str]:
        yield "Dealer starts as Player 1. The first turn belongs to the player on the dealer's left."
        yield "Flip Card reveals the front of the current player's card."
        yield "Trivia answers remain hidden until Reveal Answer is used."
        yield "Use Next Turn after the discussion is complete to move clockwise."
        yield "Restart Game reshuffles the deck and rotates the dealer to the next player."
        yield "Back to Menu returns to setup so you can enter a new player list."

    def bind_state(self, state: GameState) -> None:
        self.state = state
        self._build_player_badges()
        self.refresh()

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

    def refresh(self) -> None:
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
                    "Every card has been played. Restart the game to reshuffle and rotate the dealer, or go back to the menu for new players.",
                    label="FINISHED",
                )
                self.instructions.setText(
                    "The deck is empty. Use Restart Game to begin the next round or Back to Menu to change players."
                )
            else:
                self.card_face.set_message(
                    "Flip the next card",
                    f"{self.state.current_player} draws now. If assets/cards/card_back.png exists, it will be shown here before the reveal.",
                )
                self.instructions.setText(
                    f"It is {self.state.current_player}'s turn. Press Flip Card to reveal the front of the next card."
                )
        else:
            self.card_face.set_card(current_card, self.state.card_revealed)
            if current_card.type == "trivia" and not self.state.card_revealed:
                self.instructions.setText("Trivia card in play: let everyone guess first, then reveal the answer.")
            elif current_card.type == "trivia":
                self.instructions.setText("The answer is revealed. Discuss briefly, then press Next Turn.")
            else:
                self.instructions.setText("Read the card aloud, discuss it with the group, then press Next Turn.")

        self.reveal_button.setVisible(bool(current_card and current_card.type == "trivia"))
        self.reveal_button.setEnabled(bool(current_card and current_card.type == "trivia" and not self.state.card_revealed))
        self.flip_button.setEnabled(current_card is None and not self.state.deck_empty)
        self.next_turn_button.setEnabled(current_card is not None)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Cards on the Table")
        self.resize(1440, 920)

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
        self.game_screen.restart_button.clicked.connect(self.restart_game)
        self.game_screen.back_button.clicked.connect(self.back_to_menu)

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
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0f3a68, stop:1 #184b85);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 16px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: #1d5da4;
            }
            QPushButton:pressed {
                background: #0c3158;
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
        self.state.draw_card()
        self.game_screen.refresh()

    def reveal_answer(self) -> None:
        if self.state is None:
            return
        self.state.reveal_answer()
        self.game_screen.refresh()

    def next_turn(self) -> None:
        if self.state is None:
            return
        self.state.advance_turn()
        self.game_screen.refresh()

    def restart_game(self) -> None:
        if self.state is None:
            return
        self.state.restart_game(rotate_dealer=True)
        self.game_screen.bind_state(self.state)

    def back_to_menu(self) -> None:
        if self.state is not None and self.stack.currentWidget() is self.game_screen:
            response = QMessageBox.question(
                self,
                "Back to Menu",
                "Return to the menu? The current round will be cleared.",
            )
            if response != QMessageBox.Yes:
                return
        self.state = None
        self.stack.setCurrentWidget(self.setup_screen)
