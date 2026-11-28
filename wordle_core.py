import math
import os
import urllib.request
import torch


class HeadlessWordle:
    def __init__(self, allowed_guesses, possible_answers):
        self.allowed_guesses = tuple(allowed_guesses)
        self.possible_answers = tuple(possible_answers)

    @staticmethod
    def calculate_pattern(guess, answer):
        pattern = [0] * 5
        answer_letters = list(answer)
        for i in range(5):
            if guess[i] == answer[i]:
                pattern[i] = 2
                answer_letters[i] = None
        for i in range(5):
            if pattern[i] == 0 and guess[i] in answer_letters:
                pattern[i] = 1
                answer_letters[answer_letters.index(guess[i])] = None
        return tuple(pattern)

    def filter_pool(self, current_pool, guess, given_pattern):
        new_pool = []
        for word in current_pool:
            if self.calculate_pattern(guess, word) == given_pattern:
                new_pool.append(word)
        return tuple(new_pool)


class CudaWordleBot:
    def __init__(self, allowed_guesses, possible_answers):
        self.allowed_guesses = tuple(allowed_guesses)
        self.possible_answers = tuple(possible_answers)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.guess_to_idx = {word: i for i, word in enumerate(self.allowed_guesses)}
        self.answer_to_idx = {word: i for i, word in enumerate(self.possible_answers)}

        cache_filename = "pattern_matrix_cache.pt"
        if os.path.exists(cache_filename):
            print(f"Found cached matrix! Injecting to VRAM...")
            self.pattern_tensor = torch.load(
                cache_filename, map_location=self.device, weights_only=True
            )
        else:
            print(
                "No cache found. Pre-computing pattern matrix on CPU... (This takes a few minutes)"
            )
            self.pattern_tensor = self._build_tensor_cache()
            torch.save(self.pattern_tensor, cache_filename)

        self.cost_map = self._build_cost_map()

    def _build_cost_map(self):
        max_pool = len(self.possible_answers)
        cost_map = torch.zeros(max_pool + 1, device=self.device)
        cost_map[1], cost_map[2], cost_map[3] = 1.0, 1.5, 2.0
        for n in range(4, max_pool + 1):
            cost_map[n] = (math.log2(n) / 1.3) + 1.0
        return cost_map

    def _pattern_to_int(self, pattern):
        return sum(p * (3**i) for i, p in enumerate(pattern))

    def _build_tensor_cache(self):
        num_guesses, num_answers = len(self.allowed_guesses), len(self.possible_answers)
        matrix = torch.zeros((num_guesses, num_answers), dtype=torch.int64)
        for g_idx, guess in enumerate(self.allowed_guesses):
            for a_idx, answer in enumerate(self.possible_answers):
                pattern = HeadlessWordle.calculate_pattern(guess, answer)
                matrix[g_idx, a_idx] = self._pattern_to_int(pattern)
        return matrix.to(self.device)

    def get_best_guess(self, current_pool):
        if len(current_pool) == 1:
            return current_pool[0], 1.0
        pool_indices = [self.answer_to_idx[word] for word in current_pool]
        pool_tensor = torch.tensor(pool_indices, device=self.device)
        active_matrix = self.pattern_tensor[:, pool_tensor]
        entropies = torch.zeros(len(self.allowed_guesses), device=self.device)
        batch_size = 500
        for i in range(0, len(self.allowed_guesses), batch_size):
            batch_matrix = active_matrix[i : i + batch_size]
            counts = torch.nn.functional.one_hot(batch_matrix, num_classes=243).sum(
                dim=1
            )
            costs = self.cost_map[counts]
            costs[:, 242] = 0.0
            probabilities = counts.float() / len(current_pool)
            expected_remaining = (probabilities * costs).sum(dim=1)
            entropies[i : i + batch_size] = expected_remaining
        best_idx = (
            entropies.argmax().item() if False else entropies.argmin().item()
        )  # Explicitly choosing min cost
        return self.allowed_guesses[best_idx], entropies[best_idx].item()


def get_word_list(filename, url):
    if not os.path.exists(filename):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as response, open(filename, "wb") as f:
            f.write(response.read())
    with open(filename, "r") as f:
        return [line.strip().upper() for line in f.readlines()]
