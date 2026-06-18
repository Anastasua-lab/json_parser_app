import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import json


class JSONParserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Сервис парсинга JSON")
        self.root.geometry("900x700")

        # Проверка, что API работает на этом адресе
        self.api_url = "http://localhost:5000"

        # Вызов метода setup_ui для инициализации интерфейса
        self.setup_ui()

    def setup_ui(self):
        # Основной Frame с отступами
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Настройка весов для главного окна
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Заголовок
        title_label = ttk.Label(
            main_frame, 
            text="Сервис парсинга JSON файлов", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=10)

        # Frame для кнопок управления (используем pack)
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, pady=10, sticky=(tk.W, tk.E))
        
        load_button = ttk.Button(
            button_frame, 
            text="Загрузить JSON", 
            command=self.load_json_file
        )
        load_button.pack(side=tk.LEFT, padx=5)
        
        refresh_button = ttk.Button(
            button_frame, 
            text="Обновить список", 
            command=self.refresh_list
        )
        refresh_button.pack(side=tk.LEFT, padx=5)

        # LabelFrame для списка элементов
        list_frame = ttk.LabelFrame(
            main_frame, 
            text="Список элементов", 
            padding="5"
        )
        list_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        # Treeview для отображения данных
        columns = ('ID', 'Name', 'Description', 'Price')
        self.tree = ttk.Treeview(
            list_frame, 
            columns=columns, 
            show='headings', 
            height=12
        )
        
        # Настройка заголовков
        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Название')
        self.tree.heading('Description', text='Описание')
        self.tree.heading('Price', text='Цена')
        
        # Настройка ширины колонок
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Name', width=150)
        self.tree.column('Description', width=350)
        self.tree.column('Price', width=100, anchor='e')

        # Scrollbar для Treeview
        tree_scroll = ttk.Scrollbar(
            list_frame, 
            orient=tk.VERTICAL, 
            command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        # Размещение Treeview и Scrollbar с помощью grid
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # LabelFrame для формы ввода
        form_frame = ttk.LabelFrame(
            main_frame, 
            text="Форма элемента", 
            padding="10"
        )
        form_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        # Переменные для полей ввода
        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.desc_var = tk.StringVar()
        self.price_var = tk.StringVar()  # Используем StringVar для лучшей валидации

        # Метки и поля ввода с использованием grid
        # ID
        ttk.Label(form_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.id_entry = ttk.Entry(
            form_frame, 
            textvariable=self.id_var, 
            state='readonly', 
            width=10
        )
        self.id_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)

        # Name
        ttk.Label(form_frame, text="Название:*").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.name_entry = ttk.Entry(form_frame, textvariable=self.name_var, width=25)
        self.name_entry.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=5, pady=5)

        # Description
        ttk.Label(form_frame, text="Описание:*").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.desc_entry = ttk.Entry(form_frame, textvariable=self.desc_var, width=50)
        self.desc_entry.grid(row=1, column=1, columnspan=3, sticky=(tk.W, tk.E), padx=5, pady=5)

        # Price
        ttk.Label(form_frame, text="Цена:*").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.price_entry = ttk.Entry(form_frame, textvariable=self.price_var, width=15)
        self.price_entry.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)

        # Frame для кнопок формы (используем pack)
        form_button_frame = ttk.Frame(form_frame)
        form_button_frame.grid(row=3, column=0, columnspan=4, pady=15)
        
        self.add_button = ttk.Button(
            form_button_frame, 
            text="Добавить", 
            command=self.create_item
        )
        self.add_button.pack(side=tk.LEFT, padx=5)
        
        self.update_button = ttk.Button(
            form_button_frame, 
            text="Обновить", 
            command=self.update_item, 
            state='disabled'
        )
        self.update_button.pack(side=tk.LEFT, padx=5)
        
        self.delete_button = ttk.Button(
            form_button_frame, 
            text="Удалить", 
            command=self.delete_item, 
            state='disabled'
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(
            form_button_frame, 
            text="Очистить", 
            command=self.clear_form
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)

        # Настройка весов для растягивания элементов
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        form_frame.columnconfigure(3, weight=1)

        # Привязка события выбора строки в Treeview
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)

        # Загрузка начальных данных
        self.refresh_list()

    def load_json_file(self):
        """Загрузка внешнего JSON-файла."""
        file_path = filedialog.askopenfilename(
            title="Выберите JSON-файл",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                with open('data.json', 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=4)

                messagebox.showinfo("Успех", "JSON-файл успешно загружен!")
                self.refresh_list()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{str(e)}")

    def refresh_list(self):
        """Обновление списка элементов."""
        try:
            response = requests.get(f"{self.api_url}/items")
            if response.status_code == 200:
                items = response.json()
                # Очистка Treeview
                for item in self.tree.get_children():
                    self.tree.delete(item)
                # Добавление элементов в Treeview
                for item in items:
                    self.tree.insert('', tk.END, values=(
                        item['id'], 
                        item['name'], 
                        item['description'], 
                        f"{item['price']:.2f}"
                    ))
            else:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные. Код: {response.status_code}")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка соединения", f"Не удалось подключиться к API:\n{str(e)}")

    def clear_form(self):
        """Очистка формы."""
        self.id_var.set("")
        self.name_var.set("")
        self.desc_var.set("")
        self.price_var.set("")
        
        # Отключение кнопок Update и Delete
        self.update_button.config(state='disabled')
        self.delete_button.config(state='disabled')

    def on_tree_select(self, event):
        """Обработчик выбора строки в Treeview."""
        selected_item = self.tree.selection()
        if selected_item:
            # Получение значений из выбранной строки
            item_values = self.tree.item(selected_item[0])['values']
            # Установка значений в поля формы
            self.id_var.set(item_values[0])
            self.name_var.set(item_values[1])
            self.desc_var.set(item_values[2])
            self.price_var.set(item_values[3])
            # Включение кнопок Update и Delete
            self.update_button.config(state='normal')
            self.delete_button.config(state='normal')

    def validate_inputs(self):
        """Валидация входных данных."""
        # Проверка заполнения обязательных полей
        if not self.name_var.get().strip():
            messagebox.showerror("Ошибка валидации", "Поле 'Название' обязательно для заполнения")
            return False
        if not self.desc_var.get().strip():
            messagebox.showerror("Ошибка валидации", "Поле 'Описание' обязательно для заполнения")
            return False
        if not self.price_var.get().strip():
            messagebox.showerror("Ошибка валидации", "Поле 'Цена' обязательно для заполнения")
            return False
        
        # Проверка, можно ли преобразовать цену в число
        try:
            price = float(self.price_var.get())
            if price < 0:
                messagebox.showerror("Ошибка валидации", "Цена не может быть отрицательной")
                return False
        except ValueError:
            messagebox.showerror("Ошибка валидации", "Цена должна быть числом")
            return False
        
        return True

    def create_item(self):
        """Создание нового элемента."""
        if not self.validate_inputs():
            return

        try:
            new_item = {
                'name': self.name_var.get().strip(),
                'description': self.desc_var.get().strip(),
                'price': float(self.price_var.get())
            }
            
            response = requests.post(f"{self.api_url}/items", json=new_item)
            if response.status_code == 201:
                messagebox.showinfo("Успех", "Элемент успешно добавлен!")
                self.clear_form()
                self.refresh_list()
            else:
                error_text = response.json().get('error', 'Неизвестная ошибка')
                messagebox.showerror("Ошибка", f"Не удалось добавить элемент: {error_text}")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Цена должна быть числом!")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка соединения", f"Не удалось подключиться к API:\n{str(e)}")

    def update_item(self):
        """Обновление существующего элемента."""
        if not self.validate_inputs():
            return

        try:
            item_id = int(self.id_var.get())
            
            updated_item = {
                'name': self.name_var.get().strip(),
                'description': self.desc_var.get().strip(),
                'price': float(self.price_var.get())
            }
            
            response = requests.put(f"{self.api_url}/items/{item_id}", json=updated_item)
            if response.status_code == 200:
                messagebox.showinfo("Успех", "Элемент успешно обновлен!")
                self.clear_form()
                self.refresh_list()
            elif response.status_code == 404:
                messagebox.showwarning("Не найдено", "Элемент с таким ID не найден")
            else:
                error_text = response.json().get('error', 'Неизвестная ошибка')
                messagebox.showerror("Ошибка", f"Не удалось обновить элемент: {error_text}")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "ID и цена должны быть числами!")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка соединения", f"Не удалось подключиться к API:\n{str(e)}")

    def delete_item(self):
        """Удаление элемента."""
        item_id = self.id_var.get()
        if not item_id:
            messagebox.showwarning("Предупреждение", "Выберите элемент для удаления")
            return
        
        # Подтверждение удаления
        confirm = messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить элемент с ID {item_id}?")
        if not confirm:
            return
        
        try:
            response = requests.delete(f"{self.api_url}/items/{int(item_id)}")
            if response.status_code == 204:
                messagebox.showinfo("Успех", "Элемент успешно удален!")
                self.clear_form()
                self.refresh_list()
            elif response.status_code == 404:
                messagebox.showwarning("Не найдено", "Элемент с таким ID не найден")
            else:
                messagebox.showerror("Ошибка", f"Не удалось удалить элемент. Код: {response.status_code}")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка соединения", f"Не удалось подключиться к API:\n{str(e)}")


def main():
    root = tk.Tk()
    app = JSONParserApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()




