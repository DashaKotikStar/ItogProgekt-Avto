# player_logic.py
import random


class PlayerLogic:
    def __init__(self, name="Игрок"):
        self.name = name
        self.bon = 0
        self.inventory = [None, None, None]
        self.skip_turn = False
        self.in_mini_game = False
        self.current_path_index = 0
        self.path_data = []
        self.waiting_for_branch_decision = False
        self.selected_path = 0
        self.after_special_branch = False
        self.load_path_points()

    def load_path_points(self):
        try:
            with open("path_points.txt", "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split()
                    if len(parts) >= 4:
                        try:
                            dir_type = int(parts[0])
                            x = int(parts[1])
                            y = int(parts[2])
                            mini_str = parts[3].strip()
                            mini_id = 0
                            if mini_str.isdigit():
                                mini_id = int(mini_str)
                            else:
                                num_part = ""
                                for ch in mini_str:
                                    if ch.isdigit():
                                        num_part += ch
                                    else:
                                        break
                                mini_id = int(num_part) if num_part else 0
                            self.path_data.append((dir_type, x, y, mini_id))
                        except (ValueError, IndexError):
                            continue
        except FileNotFoundError:
            print("path_points.txt не найден. Создаётся тестовый путь.")
            for i in range(100):
                self.path_data.append((0, 100 + i * 10, 150 + i * 5, 0))

        print(f"Загружено {len(self.path_data)} точек.")

    @property
    def path_points(self):
        return [(x, y) for _, x, y, _ in self.path_data]

    def get_current_cell_info(self):
        if 0 <= self.current_path_index < len(self.path_data):
            return self.path_data[self.current_path_index]
        return (0, 0, 0, 0)

    def move_step_by_step(self, total_steps):
        steps_done = 0
        while steps_done < total_steps and self.current_path_index < len(self.path_data) - 1:
            self.current_path_index += 1
            steps_done += 1

            dir_type, x, y, mini_id = self.get_current_cell_info()

            if mini_id in (2, 10):
                print(f"[РАЗВИЛКА] Остановка на клетке {self.current_path_index + 1}")
                self.waiting_for_branch_decision = True
                self.after_special_branch = True
                break

            if mini_id in (3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 60, 61):
                self.in_mini_game = True
                print(f"[МИНИ-ИГРА] Остановка на клетке {self.current_path_index + 1} (mini_id={mini_id})")
                break

        print(f"[ХОД] Сделано шагов: {steps_done}, позиция: {self.current_path_index + 1}")

    def choose_path_from_dice(self, dice_roll):
        if not self.waiting_for_branch_decision:
            return False

        if dice_roll in (1, 2):
            self.selected_path = 1
        elif dice_roll in (3, 4):
            self.selected_path = 2
        else:
            self.selected_path = 3

        print(f"[РАЗВИЛКА] Выбран путь {self.selected_path} по кубику {dice_roll}")
        self.waiting_for_branch_decision = False
        return True

    def move_along_selected_path(self, steps):
        if self.selected_path == 0:
            return

        print(f"[РАЗВИЛКА] Движение по пути {self.selected_path} на {steps} шагов")

        found_start = False
        for i in range(self.current_path_index + 1, len(self.path_data)):
            dt, _, _, _ = self.path_data[i]
            if dt == self.selected_path:
                self.current_path_index = i
                found_start = True
                steps -= 1
                print(f"[РАЗВИЛКА] Начало пути {self.selected_path} на клетке {i + 1}")
                break

        if not found_start:
            print("[ОШИБКА] Путь не найден!")
            self.selected_path = 0
            return

        while steps > 0 and self.current_path_index < len(self.path_data) - 1:
            self.current_path_index += 1
            current_dir_type, _, _, _ = self.get_current_cell_info()
            if current_dir_type != self.selected_path and current_dir_type != 0:
                break
            steps -= 1

        print(f"[РАЗВИЛКА] Движение завершено. Позиция: {self.current_path_index + 1}")
        self.selected_path = 0

    def find_next_point_with_same_mini_id(self, current_mini_id):
        if not self.after_special_branch:
            return -1

        current_index = self.current_path_index
        for i in range(current_index + 1, len(self.path_data)):
            _, _, _, mini_id = self.path_data[i]
            if mini_id == current_mini_id:
                return i
        return -1