import os
import random
import time
from datetime import datetime

# =========================================================
# CONFIGURATION
# =========================================================

PENALTY_SECONDS = 10
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLUE_FILE = os.path.join(BASE_DIR, "clue.txt")
LEADERBOARD_FILE = os.path.join(BASE_DIR, "leaderboard.txt")

WORD_BANK = [
    "key", "door", "lamp", "vault", "lock", "code",
    "coin", "book", "map", "ring", "star", "note",
]


# =========================================================
# PLAYER CLASS (Member 3)
# =========================================================

class Player:
    """Stores player details, accumulated penalty seconds, and final escape time."""

    def __init__(self, name):
        self.name = name
        self.penalties = 0
        self.escape_time = 0

    def add_penalty(self, seconds=PENALTY_SECONDS):
        """Add penalty seconds for a wrong or invalid answer."""
        self.penalties += seconds

    def calculate_escape_time(self, elapsed_seconds):
        """Calculate and store total escape time (elapsed time + penalties)."""
        self.escape_time = elapsed_seconds + self.penalties
        return self.escape_time


# =========================================================
# ROOM 1: PRIME DOOR (Member 1)
# =========================================================

def is_prime(n):
    """Return True if n is a prime number, False otherwise."""
    if n < 2:
        return False
    for divisor in range(2, int(n ** 0.5) + 1):
        if n % divisor == 0:
            return False
    return True


def next_prime(after):
    """Return the smallest prime number strictly greater than 'after'."""
    candidate = after + 1
    while not is_prime(candidate):
        candidate += 1
    return candidate


def room1_prime_door(player):
    """Run Room 1. Returns True if cleared, False if the player quits."""
    given = random.randint(10, 100)
    answer = next_prime(given)

    print(f"\nROOM 1: Enter the next prime number after {given}.")
    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            print("You quit the game. No score was saved.")
            return False

        try:
            guess = int(user_input)
        except ValueError:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. {PENALTY_SECONDS}-second penalty.")
            continue

        if guess == answer:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


# =========================================================
# ROOM 2: FIBONACCI LOCK (Member 1)
# =========================================================

def fibonacci(n):
    """Return the nth Fibonacci number (1, 1, 2, 3, 5, 8, ...)."""
    if n <= 0:
        return 0
    if n <= 2:
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


def room2_fibonacci_lock(player):
    """Run Room 2. Returns True if cleared, False if the player quits."""
    start = random.randint(1, 5)
    length = random.randint(5, 6)
    sequence = [fibonacci(i) for i in range(start, start + length)]
    answer = fibonacci(start + length)

    seq_display = ", ".join(str(num) for num in sequence)
    print(f"\nROOM 2: {seq_display}, ?")

    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            print("You quit the game. No score was saved.")
            return False

        try:
            guess = int(user_input)
        except ValueError:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. {PENALTY_SECONDS}-second penalty.")
            continue

        if guess == answer:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


# =========================================================
# ROOM 3: TRIANGLE GATE (Member 2)
# =========================================================

def is_right_triangle(sides):
    """Return True if the 3 side lengths form a valid right-angled triangle."""
    a, b, c = sorted(sides)
    return a > 0 and (a + b > c) and (a * a + b * b == c * c)


def generate_triangle_options():
    """Return 3 triangle tuples (exact count of 1 right-angled) and its label."""
    base_triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]
    base = random.choice(base_triples)
    scale = random.randint(1, 4) if base == (3, 4, 5) else random.randint(1, 2)
    right_triangle = tuple(side * scale for side in base)

    low = max(2, right_triangle[0] - 2)
    high = right_triangle[2] + 2
    options = [right_triangle]

    while len(options) < 3:
        candidate = tuple(sorted(random.randint(low, high) for _ in range(3)))
        a, b, c = candidate
        if a + b > c and not is_right_triangle(candidate) and candidate not in options:
            options.append(candidate)

    random.shuffle(options)
    labels = ["A", "B", "C"]
    correct_index = next(i for i, opt in enumerate(options) if is_right_triangle(opt))
    return options, labels, labels[correct_index]


def room3_triangle_gate(player):
    """Run Room 3. Returns True if cleared, False if the player quits."""
    options, labels, correct_label = generate_triangle_options()

    print("\nROOM 3: Which is a right-angled triangle?")
    formatted = "  ".join(f"{label}. {sides}" for label, sides in zip(labels, options))
    print(formatted)

    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            print("You quit the game. No score was saved.")
            return False

        choice = user_input.upper()
        if choice not in labels:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. Enter A, B, or C. {PENALTY_SECONDS}-second penalty.")
            continue

        if choice == correct_label:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


# =========================================================
# ROOM 4: SECRET FILE (Member 2)
# =========================================================

def generate_clue_file(filepath=CLUE_FILE):
    """Write a randomized clue where exactly one word appears three times."""
    target = random.choice(WORD_BANK)
    num_distractors = random.randint(2, 3)
    distractors = random.sample([w for w in WORD_BANK if w != target], num_distractors)

    words = [target] * 3
    for idx, word in enumerate(distractors):
        # Distractors never appear 3 times (first is 2 or 4; others are 1 or 2)
        count = random.choice([2, 4]) if idx == 0 else random.choice([1, 2])
        words.extend([word] * count)

    random.shuffle(words)
    with open(filepath, "w", encoding="utf-8") as file:
        file.write(" ".join(words) + "\n")


def count_words(text):
    """Count word occurrences in text using a dictionary."""
    counts = {}
    for raw_word in text.split():
        word = raw_word.lower().strip(".,!?;:\"'()")
        if word:
            counts[word] = counts.get(word, 0) + 1
    return counts


def find_target_word(counts):
    """Return the word appearing exactly 3 times, or None if invalid."""
    matches = [word for word, count in counts.items() if count == 3]
    return matches[0] if len(matches) == 1 else None


def room4_secret_file(player, filepath=CLUE_FILE):
    """Run Room 4. Returns True if cleared, False on quit or file error."""
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            file.read()
    except FileNotFoundError:
        print(
            f"\nNotice: '{os.path.basename(filepath)}' was missing. "
            "Generating a new clue file..."
        )
    except OSError as exc:
        print(f"\nError accessing clue file: {exc}")
        return False

    try:
        # Regenerate each game so every run differs.
        generate_clue_file(filepath)
        with open(filepath, "r", encoding="utf-8") as file:
            content = file.read().strip()
    except OSError as exc:
        print(f"\nError reading/writing clue file: {exc}")
        return False

    answer = find_target_word(count_words(content))
    if answer is None:
        print("\nNotice: Clue file did not have exactly one triple word. Regenerating...")
        try:
            generate_clue_file(filepath)
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read().strip()
            answer = find_target_word(count_words(content))
        except OSError as exc:
            print(f"Error fixing clue file: {exc}")
            return False

    print(f"\nROOM 4: The file contains: {content}")
    print("Which word appears exactly three times?")

    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            print("You quit the game. No score was saved.")
            return False

        guess = user_input.lower()
        if not guess:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. {PENALTY_SECONDS}-second penalty.")
            continue

        if guess == answer:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


# =========================================================
# LEADERBOARD (Member 4)
# =========================================================

def load_scores(filepath=LEADERBOARD_FILE):
    """Load valid leaderboard entries sorted from fastest to slowest."""
    scores = []
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                parts = line.rsplit(",", 2)
                if len(parts) != 3:
                    continue
                name, time_str, date_str = parts
                try:
                    escape_time = int(time_str)
                except ValueError:
                    continue
                scores.append({
                    "name": name,
                    "escape_time": escape_time,
                    "date": date_str,
                })
    except FileNotFoundError:
        return []
    except OSError as exc:
        print(f"Error reading leaderboard file: {exc}")
        return []

    scores.sort(key=lambda entry: entry["escape_time"])
    return scores


def save_score(player, filepath=LEADERBOARD_FILE):
    """Append the player's name, escape time, and current date to the file."""
    date_str = datetime.now().strftime("%Y-%m-%d")
    safe_name = player.name.replace("\n", " ").replace("\r", " ")
    try:
        with open(filepath, "a", encoding="utf-8") as file:
            file.write(f"{safe_name},{player.escape_time},{date_str}\n")
    except OSError as exc:
        print(f"Error saving score to leaderboard: {exc}")


def display_leaderboard(filepath=LEADERBOARD_FILE, limit=5):
    """Display the five fastest players and the dates of their escapes."""
    scores = load_scores(filepath)
    print("\n===== LEADERBOARD (TOP 5) =====")
    if not scores:
        print("No scores recorded yet. Complete a game to claim #1!")
        return

    print(f"{'Rank':<6}{'Name':<18}{'Time':<10}{'Date'}")
    print("-" * 46)
    for rank, entry in enumerate(scores[:limit], start=1):
        display_name = entry["name"][:16]
        print(
            f"{rank:<6}{display_name:<18}"
            f"{str(entry['escape_time']) + ' s':<10}{entry['date']}"
        )


# =========================================================
# MENU, TIMER & MAIN LOOP (Member 3)
# =========================================================

def get_player_name():
    """Prompt until a non-empty name is given, or return None on 'quit'."""
    while True:
        print("Enter your name:")
        name = input(">> ").strip()
        if name.lower() == "quit":
            print("Cancelled. Returning to menu.")
            return None
        if not name:
            print("Name cannot be empty. Please enter your name or type 'quit'.")
            continue
        return name


def play_game():
    """Start a timed run through all four LogicVault rooms."""
    name = get_player_name()
    if name is None:
        return

    player = Player(name)
    start_time = time.time()

    room_sequence = (
        room1_prime_door,
        room2_fibonacci_lock,
        room3_triangle_gate,
        room4_secret_file,
    )
    for room in room_sequence:
        if not room(player):
            return

    elapsed_time = round(time.time() - start_time)
    player.calculate_escape_time(elapsed_time)

    print("\nYou escaped!")
    print(
        f"Time: {elapsed_time} s  "
        f"Penalty: {player.penalties} s  "
        f"Escape time: {player.escape_time} s"
    )
    save_score(player)


def main():
    """Display the main menu loop until the user chooses Exit."""
    try:
        while True:
            print("\n===== LOGICVAULT =====")
            print("1. Start game")
            print("2. View leaderboard")
            print("3. Exit")
            choice = input(">> ").strip()

            if choice == "1":
                play_game()
            elif choice == "2":
                display_leaderboard()
            elif choice == "3":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting LogicVault. No unfinished score was saved.")


if __name__ == "__main__":
    main()
