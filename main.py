import pygame
import random
import sys
from typing import List, Tuple, Optional

# ----------------------------------------------------------------------
# КОНСТАНТЫ (СОГЛАСНО ЗАДАНИЮ)
# ----------------------------------------------------------------------

# Размеры игрового поля
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20  # Размер ячейки
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE   # 32 ячейки
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE # 24 ячейки

# Цвета (RGB)
BLACK = (0, 0, 0)
RED = (255, 0, 0)   # Цвет яблока
GREEN = (0, 255, 0) # Цвет змейки

# Направления движения (векторы смещения по X, Y)
UP = (0, -GRID_SIZE)
DOWN = (0, GRID_SIZE)
LEFT = (-GRID_SIZE, 0)
RIGHT = (GRID_SIZE, 0)

# ----------------------------------------------------------------------
# КЛАССЫ ИГРОВЫХ ОБЪЕКТОВ
# ----------------------------------------------------------------------

class GameObject:
    """Базовый класс для всех игровых объектов (Яблоко, Змейка)."""
    
    def __init__(self, position: Tuple[int, int], body_color: Tuple[int, int]):
        """
        Инициализирует базовые атрибуты объекта.
        :param position: Начальная позиция объекта (кортеж X, Y).
        :param body_color: Цвет объекта (кортеж RGB).
        """
        self.position = position
        self.body_color = body_color

    def draw(self, surface: pygame.Surface) -> None:
        """
        Абстрактный метод для отрисовки объекта на экране.
        Должен быть переопределен в дочерних классах.
        """
        pass # pass, так как это абстрактный метод

class Apple(GameObject):
    """Класс, описывающий яблоко и его поведение."""
    
    def __init__(self):
        """
        Инициализирует яблоко, устанавливает цвет и случайную позицию.
        """
        # Яблоко всегда красное
        super().__init__(position=(0, 0), body_color=RED) 
        self.randomize_position()

    def randomize_position(self) -> None:
        """
        Устанавливает случайное положение яблока на игровом поле.
        Позиция выбирается в пределах сетки.
        """
        # Выбираем случайные координаты, кратные GRID_SIZE
        x = random.randint(0, GRID_WIDTH - 1) * GRID_SIZE
        y = random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        self.position = (x, y)

    def draw(self, surface: pygame.Surface) -> None:
        """
        Отрисовывает яблоко как квадрат на игровой поверхности.
        """
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.body_color, rect)

class Snake(GameObject):
    """Класс, описывающий змейку и ее поведение."""

    def __init__(self):
        """
        Инициализирует начальное состояние змейки.
        """
        # Змейка всегда зеленая
        super().__init__(position=(0, 0), body_color=GREEN) 
        
        # Начальная позиция: центр поля
        initial_x = (GRID_WIDTH // 2) * GRID_SIZE
        initial_y = (GRID_HEIGHT // 2) * GRID_SIZE
        
        self.length: int = 1
        # positions: Список координат сегментов, начальная позиция — голова.
        self.positions: List[Tuple[int, int]] = [(initial_x, initial_y)]
        
        # Начальное направление движения — вправо
        self.direction: Tuple[int, int] = RIGHT
        
        # Следующее направление (для предотвращения движения назад за 1 такт)
        self.next_direction: Optional[Tuple[int, int]] = None
        
        # Переменная для хранения координат хвоста, который будет "затираться"
        self.last_tail_position: Optional[Tuple[int, int]] = None

    def get_head_position(self) -> Tuple[int, int]:
        """Возвращает позицию головы змейки (первый элемент в списке positions)."""
        return self.positions[0]

    def update_direction(self) -> None:
        """
        Обновляет текущее направление движения, если задано следующее направление 
        и оно не противоположно текущему (предотвращает движение назад).
        """
        if self.next_direction:
            # Проверка, не является ли новое направление противоположным текущему
            x_dir, y_dir = self.direction
            x_next, y_next = self.next_direction
            
            # Если сумма смещений по X или Y не равна нулю, направления не противоположны
            if x_dir + x_next != 0 or y_dir + y_next != 0:
                self.direction = self.next_direction
            
            self.next_direction = None

    def move(self) -> None:
        """
        Обновляет позицию змейки: добавляет новую голову и удаляет хвост (если не растет).
        """
        # Текущая позиция головы
        head_x, head_y = self.get_head_position()
        
        # Определяем новую позицию головы
        dir_x, dir_y = self.direction
        new_head_x = head_x + dir_x
        new_head_y = head_y + dir_y

        # Реализация обхода стен (проход сквозь одну стену и появление с противоположной)
        if new_head_x < 0:
            new_head_x = SCREEN_WIDTH - GRID_SIZE
        elif new_head_x >= SCREEN_WIDTH:
            new_head_x = 0
            
        if new_head_y < 0:
            new_head_y = SCREEN_HEIGHT - GRID_SIZE
        elif new_head_y >= SCREEN_HEIGHT:
            new_head_y = 0

        new_head_position = (new_head_x, new_head_y)

        # Добавляем новую голову в начало списка
        self.positions.insert(0, new_head_position)
        
        # Если змейка не выросла (длина списка > требуемой длины), удаляем хвост
        if len(self.positions) > self.length:
            # Сохраняем позицию хвоста для "затирания следа"
            self.last_tail_position = self.positions.pop()
        else:
            self.last_tail_position = None # Змейка выросла, хвост не удалялся

    def draw(self, surface: pygame.Surface) -> None:
        """
        Отрисовывает змейку на экране и затирает след от хвоста.
        """
        # 1. Затирание следа: отрисовываем черный квадрат на месте бывшего хвоста
        if self.last_tail_position:
            rect = pygame.Rect(self.last_tail_position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, BLACK, rect)
            self.last_tail_position = None

        # 2. Отрисовка всех сегментов
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, self.body_color, rect)

    def reset(self) -> None:
        """
        Сбрасывает змейку в начальное состояние после столкновения с собой.
        """
        # Начальная позиция: центр поля
        initial_x = (GRID_WIDTH // 2) * GRID_SIZE
        initial_y = (GRID_HEIGHT // 2) * GRID_SIZE
        
        self.length = 1
        self.positions = [(initial_x, initial_y)]
        self.direction = RIGHT
        self.next_direction = None
        self.last_tail_position = None

# ----------------------------------------------------------------------
# ФУНКЦИИ ЛОГИКИ ИГРЫ
# ----------------------------------------------------------------------

def handle_keys(snake: Snake) -> None:
    """
    Обрабатывает нажатия клавиш для изменения направления движения змейки.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                snake.next_direction = UP
            elif event.key == pygame.K_DOWN:
                snake.next_direction = DOWN
            elif event.key == pygame.K_LEFT:
                snake.next_direction = LEFT
            elif event.key == pygame.K_RIGHT:
                snake.next_direction = RIGHT

def check_for_eat(snake: Snake, apple: Apple) -> None:
    """
    Проверяет, съела ли змейка яблоко.
    Если да, увеличивает длину змейки и перемещает яблоко.
    """
    if snake.get_head_position() == apple.position:
        # Увеличиваем длину змейки
        snake.length += 1
        # Перемещаем яблоко на новую случайную позицию
        apple.randomize_position()

def check_for_collision(snake: Snake) -> bool:
    """
    Проверяет, столкнулась ли змейка сама с собой.
    :return: True, если произошло столкновение, False в противном случае.
    """
    # Столкновение происходит, если позиция головы совпадает с позицией любого
    # другого сегмента тела (начиная с индекса 1).
    head = snake.get_head_position()
    body = snake.positions[1:]
    
    return head in body

# ----------------------------------------------------------------------
# ОСНОВНОЙ ИГРОВОЙ ЦИКЛ
# ----------------------------------------------------------------------

def main():
    """Основной игровой цикл."""
    
    # Инициализация Pygame и настройка окна
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Изгиб Питона (Змейка)")
    clock = pygame.time.Clock()
    
    # Создание экземпляров классов Snake и Apple
    snake = Snake()
    apple = Apple()
    
    # Игровой цикл
    while True:
        # 1. Обработка событий
        handle_keys(snake)
        
        # 2. Обновление направления движения
        snake.update_direction()
        
        # 3. Движение змейки (модификация списка positions)
        snake.move()
        
        # 4. Проверка, съела ли змейка яблоко
        check_for_eat(snake, apple)
        
        # 5. Проверка столкновения змейки с собой
        if check_for_collision(snake):
            # Сброс игры
            snake.reset()
            # Очистка экрана после сброса (чтобы удалить старую змейку)
            screen.fill(BLACK) 
            
        # 6. Отрисовка объектов (Apple сначала, чтобы змейка была сверху)
        # Отрисовка змейки также стирает след хвоста
        apple.draw(screen) 
        snake.draw(screen)
        
        # 7. Обновление экрана
        pygame.display.update()
        
        # 8. Замедление "течения событий"
        # Частота кадров (движение змейки) - 20 раз в секунду
        clock.tick(20)

if __name__ == '__main__':
    main()
