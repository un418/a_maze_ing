"""Terminal screen, cursor and menu control, shared by the terminal renderers.

Functions:
    clear_term: Clear the terminal.
    hide_term_cursor: Hide the terminal cursor.
    show_term_cursor: Show the terminal cursor again.
    show_menu: Show the app menu and read a choice.
"""


def clear_term() -> None:
    """Clear the terminal."""
    # Deprecated: os.system('cls' if os.name == 'nt' else 'clear')
    # An external command is overkill here, and less portable
    # \033[H: cursor to the top-left corner, \033[2J: erase the screen
    print("\033[H\033[2J", end="")


def hide_term_cursor() -> None:
    """Hide the terminal cursor during the animation."""
    print("\033[?25l")


def show_term_cursor() -> None:
    """Show the terminal cursor again."""
    print("\033[?25h")


def show_menu() -> str:
    """Show app menu

    Returns:
        The typed choice without surrounding spaces, not validated.
    """

    print("=== A-MAZE-ING ===")
    print("1. Regenerate maze")
    print("2. Show / hide shortest path")
    print("3. Change wall colour")
    print("4. Quit")

    choice: str = input("Choice (1-4): ").strip()
    return choice
