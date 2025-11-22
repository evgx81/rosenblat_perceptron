import tkinter as tk
import numpy as np

ROWS_NUM = 15
COLS_NUM = 15


class RosenblattPerceptron:

    def __init__(self):
        # Генерируем рандомные веса
        self.weights = np.random.rand(ROWS_NUM, COLS_NUM)
        # Указываем скорость обучения
        self.nu = 0.5
        # Результат перемножения весов и входного вектора x
        self.result_sum = 0
        # Флаг, обучен ли персептрон
        self.is_trained = False

    def increase_weights(self, x_input):
        for i in range(self.weights.shape[0]):
            for j in range(self.weights.shape[1]):
                self.weights[i, j] = self.weights[i, j] + self.nu * x_input[i, j]

    def decrease_weights(self, x_input):
        for i in range(self.weights.shape[0]):
            for j in range(self.weights.shape[1]):
                self.weights[i, j] = self.weights[i, j] - self.nu * x_input[i, j]

    def analyze(self, input_matrix) -> str:
        self.result_sum = np.sum(np.multiply(input_matrix, self.weights))

    def learn_on_test_pictures(self):
        with open("examples.txt") as examples_file:
            rows = [line.rstrip("\n") for line in examples_file if line.strip()]

        examples_data = []
        i = 0

        while i < len(rows):
            corresponding_digit = str(rows[i])
            i += 1

            # Создаем и заполняем матрицу
            x_input = np.zeros((ROWS_NUM, ROWS_NUM), dtype=int)
            for x in range(ROWS_NUM):
                if i >= len(rows):
                    break
                line = rows[i]
                for y in range(len(line)):
                    x_input[x, y] = int(line[y])
                i += 1

            if x_input.shape == (ROWS_NUM, ROWS_NUM):
                # Суммируем произведения соответсвующих входов и весов
                self.analyze(x_input)

                # Если ожидаем "5", но сумма < 0, то дообучаем, увеличивая веса
                if corresponding_digit == "5" and self.result_sum < 0:
                    self.increase_weights(x_input)
                 # Если ожидаем "3", но сумма >= 0, то дообучаем, уменьшая веса
                elif corresponding_digit == "3" and self.result_sum >= 0:
                    self.decrease_weights(x_input)

                examples_data.append({"digit": corresponding_digit, "cells": x_input})

        self.is_trained = True


class DrawingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Распознавание чисел 3 и 5")

        # Настройки сетки
        self.grid_size = 20  # размер клетки в пикселях
        self.rows = ROWS_NUM
        self.cols = COLS_NUM

        # Цвета
        self.bg_color = "white"
        self.grid_color = "lightgray"
        self.draw_color = "black"

        # Создаем холст
        self.canvas_width = self.cols * self.grid_size
        self.canvas_height = self.rows * self.grid_size

        self.canvas = tk.Canvas(
            root, width=self.canvas_width, height=self.canvas_height, bg=self.bg_color
        )
        self.canvas.pack(padx=10, pady=10)

        # Создает панель управления
        self.control_frame = tk.Frame(self.root)
        self.control_frame.pack(pady=5)

        # Храним состояние клеток (0 - пустая, 1 - закрашенная)
        self.input_image = np.zeros((self.rows, self.cols))

        # Созздаем экземпляр персептрона Розенблатта
        self.rosenblatt_perceptron = RosenblattPerceptron()

        # Создаем панель управления
        self.__create_control_panel()

        # Рисуем сетку
        self.__draw_grid()

        # Привязываем события мыши
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<Button-1>", self.on_click)

    def on_analyze_click(self):
        self.rosenblatt_perceptron.analyze(self.input_image)
        detected_digit = "5" if self.rosenblatt_perceptron.result_sum >= 0 else "3"
        self.result_label.config(text=f"Ответ: {detected_digit}")

    def on_no_button_click(self):
        self.result_label.config(text="Печально( Но я обучился на этом примере!")

        # Если ошиблись, но сумма больше 0, значит ожидали "3", но получили "5" => уменьшаем веса 
        if self.rosenblatt_perceptron.result_sum >= 0:
            self.rosenblatt_perceptron.decrease_weights(self.input_image)
        else:
            # Ожидали "5", но получили "3" => уменьшаем веса 
            self.rosenblatt_perceptron.increase_weights(self.input_image)

    def on_learn_click(self):
        self.rosenblatt_perceptron.learn_on_test_pictures()
        self.__create_control_panel()

    def __create_control_panel(self):
        """Создает панель управления"""
        # Очищаем предыдущие элементы
        for widget in self.control_frame.winfo_children():
            widget.destroy()

        if not self.rosenblatt_perceptron.is_trained:
            # Кнопка обучения на готовых картинках
            learn_btn = tk.Button(
                self.control_frame,
                text="Обучить",
                command=self.on_learn_click,
            )
            learn_btn.pack(padx=5)
        else:
            # Поле для вывода результата распознавания
            self.result_label = tk.Label()
            self.result_label.pack(expand=True)

            # Кнопка для отметки, что введенное изображение нужно распознать
            self.analyze_btn = tk.Button(
                self.control_frame, text="Анализ", command=self.on_analyze_click
            )
            self.analyze_btn.pack(side=tk.LEFT, padx=5)

            # Кнопка для отметки, что результат распознавания неверный
            self.no_btn = tk.Button(
                self.control_frame, text="Нет", command=self.on_no_button_click
            )
            self.no_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка очистки
        clear_btn = tk.Button(
            self.control_frame, text="Очистить", command=self.clear_canvas
        )
        clear_btn.pack(side=tk.RIGHT, padx=5)

    def __draw_grid(self):
        """Рисует сетку"""
        # Вертикальные линии
        for col in range(self.cols + 1):
            x = col * self.grid_size
            self.canvas.create_line(
                x, 0, x, self.canvas_height, fill=self.grid_color, tags="grid"
            )

        # Горизонтальные линии
        for row in range(self.rows + 1):
            y = row * self.grid_size
            self.canvas.create_line(
                0, y, self.canvas_width, y, fill=self.grid_color, tags="grid"
            )

    def get_cell_coordinates(self, x, y):
        """Возвращает координаты клетки по координатам мыши"""
        col = x // self.grid_size
        row = y // self.grid_size
        return row, col

    def fill_cell(self, row, col):
        """Закрашивает клетку"""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            x1 = col * self.grid_size
            y1 = row * self.grid_size
            x2 = x1 + self.grid_size
            y2 = y1 + self.grid_size

            # Создаем прямоугольник (клетку)
            self.canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                fill=self.draw_color,
                outline=self.grid_color,
                tags=f"cell_{row}_{col}",
            )
            self.input_image[row][col] = 1

    def clear_cell(self, row, col):
        """Очищает клетку"""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            # Удаляем все элементы с тегом этой клетки
            self.canvas.delete(f"cell_{row}_{col}")
            self.input_image[row][col] = 0

    def on_click(self, event):
        """Обработчик клика мыши"""
        row, col = self.get_cell_coordinates(event.x, event.y)
        if self.input_image[row][col] == 0:
            self.fill_cell(row, col)
        else:
            self.clear_cell(row, col)

    def on_drag(self, event):
        """Обработчик перетаскивания мыши"""
        row, col = self.get_cell_coordinates(event.x, event.y)

        # Закрашиваем клетку при перетаскивании
        if 0 <= row < self.rows and 0 <= col < self.cols:
            if self.input_image[row][col] == 0:
                self.fill_cell(row, col)

    def clear_canvas(self):
        """Очищает весь холст"""
        # Удаляем все клетки
        for row in range(self.rows):
            for col in range(self.cols):
                self.clear_cell(row, col)

        # Убираем текст с текстом распознавания изображения
        if self.rosenblatt_perceptron.is_trained:
            self.result_label.config(text="")

        # Перерисовываем сетку
        self.canvas.delete("grid")
        self.__draw_grid()


def main():

    root = tk.Tk()
    app = DrawingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
