import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Movie Library - Личная кинотека")
        self.root.geometry("900x600")
        self.root.resizable(True, True)
        
        self.data_file = "movies.json"
        self.movies = []
        self.load_data()
        
        self.setup_ui()
        self.refresh_table()
    
    def setup_ui(self):
        """Настройка интерфейса"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # === Фрейм ввода данных ===
        input_frame = ttk.LabelFrame(main_frame, text="Добавление нового фильма", padding="10")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Поля ввода
        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.title_entry = ttk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text="Жанр:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.genre_entry = ttk.Entry(input_frame, width=20)
        self.genre_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(input_frame, text="Год:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.year_entry = ttk.Entry(input_frame, width=10)
        self.year_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky=tk.W, padx=5)
        self.rating_entry = ttk.Entry(input_frame, width=10)
        self.rating_entry.grid(row=1, column=3, padx=5, pady=5)
        
        ttk.Button(input_frame, text="➕ Добавить фильм", command=self.add_movie).grid(row=1, column=4, padx=20, pady=5)
        
        # === Фрейм фильтрации ===
        filter_frame = ttk.LabelFrame(main_frame, text="Фильтрация", padding="10")
        filter_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(filter_frame, text="Фильтр по жанру:").grid(row=0, column=0, padx=5)
        self.genre_filter = ttk.Combobox(filter_frame, values=[], width=20)
        self.genre_filter.grid(row=0, column=1, padx=5)
        self.genre_filter.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())
        
        ttk.Label(filter_frame, text="Фильтр по году:").grid(row=0, column=2, padx=5)
        self.year_filter = ttk.Combobox(filter_frame, values=[], width=10)
        self.year_filter.grid(row=0, column=3, padx=5)
        self.year_filter.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())
        
        ttk.Button(filter_frame, text="🔄 Сбросить фильтры", command=self.reset_filters).grid(row=0, column=4, padx=20)
        
        # === Таблица фильмов ===
        table_frame = ttk.LabelFrame(main_frame, text="Список фильмов", padding="10")
        table_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Создание таблицы
        columns = ('id', 'title', 'genre', 'year', 'rating')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # Настройка заголовков
        self.tree.heading('id', text='ID')
        self.tree.heading('title', text='Название')
        self.tree.heading('genre', text='Жанр')
        self.tree.heading('year', text='Год')
        self.tree.heading('rating', text='Рейтинг')
        
        # Настройка ширины колонок
        self.tree.column('id', width=50)
        self.tree.column('title', width=300)
        self.tree.column('genre', width=150)
        self.tree.column('year', width=80)
        self.tree.column('rating', width=80)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Кнопки управления
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="✏️ Редактировать", command=self.edit_movie).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🗑️ Удалить", command=self.delete_movie).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="💾 Экспорт JSON", command=self.export_json).pack(side=tk.LEFT, padx=5)
        
        # Настройка веса для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
    
    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.movies = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.movies = []
        else:
            # Добавляем тестовые данные
            self.movies = [
                {"id": 1, "title": "Побег из Шоушенка", "genre": "Драма", "year": 1994, "rating": 9.3},
                {"id": 2, "title": "Крёстный отец", "genre": "Криминал", "year": 1972, "rating": 9.2},
                {"id": 3, "title": "Тёмный рыцарь", "genre": "Боевик", "year": 2008, "rating": 9.0},
                {"id": 4, "title": "Криминальное чтиво", "genre": "Криминал", "year": 1994, "rating": 8.9},
            ]
            self.save_data()
    
    def save_data(self):
        """Сохранение данных в JSON"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=2)
    
    def validate_movie(self, title, genre, year, rating):
        """Проверка корректности ввода"""
        if not title or not genre:
            messagebox.showerror("Ошибка", "Название и жанр не могут быть пустыми!")
            return False
        
        try:
            year_int = int(year)
            if year_int < 1888 or year_int > datetime.now().year + 5:
                messagebox.showerror("Ошибка", f"Год должен быть между 1888 и {datetime.now().year + 5}!")
                return False
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть числом!")
            return False
        
        try:
            rating_float = float(rating)
            if rating_float < 0 or rating_float > 10:
                messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10!")
                return False
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            return False
        
        return True
    
    def add_movie(self):
        """Добавление нового фильма"""
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year = self.year_entry.get().strip()
        rating = self.rating_entry.get().strip()
        
        if not self.validate_movie(title, genre, year, rating):
            return
        
        # Генерация нового ID
        new_id = max([m['id'] for m in self.movies]) + 1 if self.movies else 1
        
        new_movie = {
            "id": new_id,
            "title": title,
            "genre": genre,
            "year": int(year),
            "rating": float(rating)
        }
        
        self.movies.append(new_movie)
        self.save_data()
        
        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)
        
        self.update_filters()
        self.apply_filters()
        messagebox.showinfo("Успех", f"Фильм '{title}' успешно добавлен!")
    
    def edit_movie(self):
        """Редактирование выбранного фильма"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите фильм для редактирования!")
            return
        
        item = self.tree.item(selected[0])
        movie_id = item['values'][0]
        
        # Поиск фильма
        movie = next((m for m in self.movies if m['id'] == movie_id), None)
        if not movie:
            return
        
        # Диалог редактирования
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Редактирование фильма")
        edit_window.geometry("400x300")
        edit_window.resizable(False, False)
        
        ttk.Label(edit_window, text="Название:").pack(pady=5)
        title_entry = ttk.Entry(edit_window, width=40)
        title_entry.insert(0, movie['title'])
        title_entry.pack()
        
        ttk.Label(edit_window, text="Жанр:").pack(pady=5)
        genre_entry = ttk.Entry(edit_window, width=40)
        genre_entry.insert(0, movie['genre'])
        genre_entry.pack()
        
        ttk.Label(edit_window, text="Год:").pack(pady=5)
        year_entry = ttk.Entry(edit_window, width=10)
        year_entry.insert(0, str(movie['year']))
        year_entry.pack()
        
        ttk.Label(edit_window, text="Рейтинг (0-10):").pack(pady=5)
        rating_entry = ttk.Entry(edit_window, width=10)
        rating_entry.insert(0, str(movie['rating']))
        rating_entry.pack()
        
        def save_changes():
            title = title_entry.get().strip()
            genre = genre_entry.get().strip()
            year = year_entry.get().strip()
            rating = rating_entry.get().strip()
            
            if not self.validate_movie(title, genre, year, rating):
                return
            
            movie['title'] = title
            movie['genre'] = genre
            movie['year'] = int(year)
            movie['rating'] = float(rating)
            
            self.save_data()
            self.update_filters()
            self.apply_filters()
            edit_window.destroy()
            messagebox.showinfo("Успех", "Фильм успешно обновлён!")
        
        ttk.Button(edit_window, text="Сохранить", command=save_changes).pack(pady=20)
    
    def delete_movie(self):
        """Удаление выбранного фильма"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите фильм для удаления!")
            return
        
        item = self.tree.item(selected[0])
        movie_id = item['values'][0]
        movie_title = item['values'][1]
        
        if messagebox.askyesno("Подтверждение", f"Удалить фильм '{movie_title}'?"):
            self.movies = [m for m in self.movies if m['id'] != movie_id]
            self.save_data()
            self.update_filters()
            self.apply_filters()
            messagebox.showinfo("Успех", "Фильм успешно удалён!")
    
    def update_filters(self):
        """Обновление списков фильтров"""
        genres = sorted(set(m['genre'] for m in self.movies))
        years = sorted(set(m['year'] for m in self.movies))
        
        self.genre_filter['values'] = ['Все'] + genres
        self.year_filter['values'] = ['Все'] + [str(y) for y in years]
    
    def apply_filters(self):
        """Применение фильтров"""
        selected_genre = self.genre_filter.get()
        selected_year = self.year_filter.get()
        
        filtered_movies = self.movies.copy()
        
        if selected_genre and selected_genre != 'Все':
            filtered_movies = [m for m in filtered_movies if m['genre'] == selected_genre]
        
        if selected_year and selected_year != 'Все':
            filtered_movies = [m for m in filtered_movies if m['year'] == int(selected_year)]
        
        self.display_movies(filtered_movies)
    
    def reset_filters(self):
        """Сброс фильтров"""
        self.genre_filter.set('')
        self.year_filter.set('')
        self.display_movies(self.movies)
    
    def display_movies(self, movies):
        """Отображение фильмов в таблице"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Добавление фильмов
        for movie in movies:
            self.tree.insert('', tk.END, values=(
                movie['id'],
                movie['title'],
                movie['genre'],
                movie['year'],
                f"{movie['rating']:.1f}"
            ))
    
    def refresh_table(self):
        """Обновление таблицы"""
        self.update_filters()
        self.display_movies(self.movies)
    
    def export_json(self):
        """Экспорт данных в JSON"""
        export_file = f"movies_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(export_file, 'w', encoding='utf-8') as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Экспорт", f"Данные экспортированы в файл:\n{export_file}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()
