import os, urllib.request, json, datetime
from wordle_core import CudaWordleBot, HeadlessWordle, get_word_list

STATS_FILE = "wordle_stats.json"


def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r") as f:
            stats = json.load(f)
        if "history" not in stats:
            stats["history"] = []
        return stats
    return {"games_played": 0, "total_guesses": 0, "history": []}


def save_stats(stats):
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f, indent=4)


def fetch_todays_cheat_word():
    try:
        today = datetime.date.today().strftime("%Y-%m-%d")
        url = f"https://www.nytimes.com/svc/wordle/v2/{today}.json"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read()).get("solution", "").upper()
    except:
        return None


def play_interactive_game(bot, engine, stats):
    current_pool, rogue_pool = bot.possible_answers, bot.allowed_guesses
    turn, best_guess, expected_cost, rogue_mode_active = 1, "SALET", 3.42, False

    current_average = (
        (stats["total_guesses"] / stats["games_played"])
        if stats["games_played"] > 0
        else 0.0
    )
    last_game_score = stats["history"][-1]["score"] if stats["history"] else 0

    print("\n" + "=" * 40 + "\n🟢 NEW WORDLE GAME STARTED\n" + "=" * 40)
    print(f"📊 CURRENT AVERAGE:   {current_average:.2f}")
    print(f"📉 LAST GAME SCORE:   {last_game_score if last_game_score > 0 else 'N/A'}")

    auto_cheat_pending, cheat_word = False, None
    if current_average > 3.5 and stats["games_played"] > 0:
        cheat_word = fetch_todays_cheat_word()
        if cheat_word:
            auto_cheat_pending = True
            print("🚨 THRESHOLD BREACHED: Tactical Turn-2 Cheat Armed.")

    while turn <= 6:
        print(f"\n--- TURN {turn} ---")
        if rogue_mode_active:
            print(f"⚠️ OBSCURE MODE: {len(current_pool)} words remaining.")
        else:
            print(f"Standard Pool: {len(current_pool)} words.")

        print(f"\n🤖 I suggest: >> {best_guess} <<")
        user_input = input("Enter colors (1=G, 2=Y, 0=B)").strip()

        if user_input == "JOSHJOSHJOSH":
            cheat_word = fetch_todays_cheat_word()
            print(f"✅ NYT Answer: >> {cheat_word} <<")
            continue

        if user_input in ["win", "11111"]:
            final_word = fetch_todays_cheat_word() or best_guess
            stats["games_played"] += 1
            stats["total_guesses"] += turn
            stats["history"].append(
                {"word": final_word, "score": turn, "date": str(datetime.date.today())}
            )
            save_stats(stats)
            print(
                f"🎉 Solved in {turn}! New Average: {(stats['total_guesses'] / stats['games_played']):.2f}"
            )
            return

        # --- UPDATED VALIDATION FOR 1, 2, 0 ---
        if len(user_input) != 5 or not all(c in "120" for c in user_input):
            print("❌ Invalid input. Use 5 digits: 1 (Green), 2 (Yellow), or 0 (Gray).")
            continue

        # --- UPDATED MAPPING: 0 = Gray (0), 2 = Yellow (1), 1 = Green (2) ---
        char_map = {"0": 0, "2": 1, "1": 2}
        pattern_tuple = tuple(char_map[c] for c in user_input)

        current_pool = engine.filter_pool(current_pool, best_guess, pattern_tuple)
        rogue_pool = engine.filter_pool(rogue_pool, best_guess, pattern_tuple)

        if len(current_pool) == 0 and not rogue_mode_active:
            print("🚨 ACTIVATING OBSCURE MODE!")
            rogue_mode_active, current_pool = True, rogue_pool

        turn += 1
        if turn > 6:
            break

        if turn == 2 and auto_cheat_pending:
            best_guess = cheat_word
        elif not rogue_mode_active:
            if len(current_pool) > 1:
                print("Thinking...")
                best_guess, expected_cost = bot.get_best_guess(current_pool)
            elif len(current_pool) == 1:
                best_guess = current_pool[0]
        else:
            best_guess = current_pool[0]

    final_word = fetch_todays_cheat_word() or "UNKNOWN"
    stats["games_played"] += 1
    stats["total_guesses"] += 7
    stats["history"].append(
        {"word": final_word, "score": 7, "date": str(datetime.date.today())}
    )
    save_stats(stats)
    print(f"💀 Game Over. The word was: {final_word}")


if __name__ == "__main__":
    ANS_URL = "https://gist.githubusercontent.com/cfreshman/a03ef2cba789d8cf00c08f767e0fad7b/raw/wordle-answers-alphabetical.txt"
    GUE_URL = "https://gist.githubusercontent.com/cfreshman/cdcdf777450c5b5301e439061d29694c/raw/wordle-allowed-guesses.txt"
    real_answers = get_word_list("answers.txt", ANS_URL)
    real_guesses = real_answers + get_word_list("guesses.txt", GUE_URL)
    engine = HeadlessWordle(real_guesses, real_answers)
    bot = CudaWordleBot(real_guesses, real_answers)
    stats = load_stats()

    print("\n✅ VRAM Loaded. Ready to play.")
    print("How to enter patterns:")
    print("  1 = Green  (Right letter, right spot)")
    print("  2 = Yellow (Right letter, wrong spot)")
    print("  0 = Black/Gray (Letter not in word)")
    print("Example: If Wordle shows 🟩⬛🟨⬛⬛, type '10200'\n")

    while True:
        play_interactive_game(bot, engine, stats)
        if input("\nPlay again? (y/n): ").lower() != "y":
            break
