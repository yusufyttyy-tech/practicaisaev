import flet as ft
from datetime import datetime
import json
import os


class Task:
    def __init__(self, title, description="", due_date=None, category="Общее", completed=False):
        self.id = int(datetime.now().timestamp() * 1000)
        self.title = title
        self.description = description
        self.due_date = due_date
        self.category = category
        self.completed = completed
        self.created_at = datetime.now()


def main(page: ft.Page):
    # Настройки
    page.title = "TaskMaster"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.bgcolor = "#F8F9FA"
    page.window_width = 720
    page.window_height = 1280
    page.window_resizable = False

    # Цвета
    colors = {
        'primary': '#4A6FA5', 'light': '#F8F9FA', 'white': '#FFFFFF',
        'danger': '#F44336', 'success': '#4CAF50', 'warning': '#FFC107',  # Добавлено!
        'grey': '#6C757D', 'dark': '#343A40', 'light_grey': '#E9ECEF',
        'primary_light': '#E3F2FD'
    }

    # Категории
    categories = ["Общее", "Работа", "Личное", "Учеба"]
    tasks = []
    current_view = "tasks"
    selected_category = "Все"
    editing_task = None

    # Функции
    def load_tasks():
        if os.path.exists('tasks.json'):
            try:
                with open('tasks.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    tasks.clear()
                    for item in data:
                        task = Task(item['title'], item['description'])
                        task.id = item['id']
                        task.completed = item['completed']
                        task.category = item.get('category', 'Общее')
                        task.created_at = datetime.strptime(item['created_at'], "%Y-%m-%d %H:%M:%S")
                        if item['due_date']:
                            try:
                                task.due_date = datetime.strptime(item['due_date'], "%Y-%m-%d %H:%M")
                            except:
                                task.due_date = None
                        tasks.append(task)
            except Exception as e:
                print(f"Ошибка загрузки: {e}")
                tasks.clear()

    def save_tasks():
        data = []
        for task in tasks:
            task_data = {
                'id': task.id, 'title': task.title, 'description': task.description,
                'due_date': task.due_date.strftime("%Y-%m-%d %H:%M") if task.due_date else None,
                'category': task.category, 'completed': task.completed,
                'created_at': task.created_at.strftime("%Y-%m-%d %H:%M:%S")
            }
            data.append(task_data)
        with open('tasks.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


    # Элементы интерфейса
    app_bar = ft.Container(
        content=ft.Row([
            ft.Text("📋 TaskMaster", size=24, weight="bold", color=colors['white'], expand=True),
            ft.Container(
                content=ft.Text("0 задач", size=16, color=colors['white']),
                padding=ft.padding.all(5), bgcolor=colors['primary'], border_radius=10
            )
        ], alignment="spaceBetween"),
        bgcolor=colors['primary'], padding=20, height=70
    )

    content_area = ft.Container(expand=True, padding=20, bgcolor=colors['light'], content=ft.Column())
    tasks_list = ft.ListView(expand=True, spacing=10, height=900)

    # Форма задачи
    add_task_title = ft.TextField(label="Название", hint_text="Что сделать?", filled=True,
                                  border_radius=10, bgcolor=colors['white'], width=680)
    add_task_desc = ft.TextField(label="Описание", multiline=True, min_lines=3, max_lines=5,
                                 filled=True, border_radius=10, bgcolor=colors['white'], width=680)
    add_task_date = ft.TextField(label="Срок (дд.мм.гггг)", hint_text="31.12.2024",
                                 filled=True, border_radius=10, bgcolor=colors['white'], width=680)
    category_dropdown = ft.Dropdown(
        label="Категория",
        options=[ft.dropdown.Option(cat) for cat in categories],
        value="Общее",
        filled=True,
        border_radius=10,
        bgcolor=colors['white'],
        width=680
    )

    # Управление задачами
    def get_due_date_status(due_date):
        if not due_date:
            return {"text": "⏳ Без срока", "color": colors['grey']}

        try:
            today = datetime.now().date()
            due = due_date.date()
            diff = (due - today).days

            if diff < 0:
                return {"text": "❌ Просрочено", "color": colors['danger']}
            elif diff == 0:
                return {"text": "🔥 Сегодня", "color": colors['danger']}
            elif diff == 1:
                return {"text": "⚠️ Завтра", "color": "#FF9800"}
            elif diff <= 3:
                return {"text": f"⏰ Через {diff} д.", "color": "#FFC107"}
            elif diff <= 7:
                return {"text": f"📅 Через {diff} д.", "color": "#2196F3"}
            else:
                return {"text": f"📅 {due.strftime('%d.%m.%Y')}", "color": colors['dark']}
        except:
            return {"text": "Без срока", "color": colors['grey']}

    def create_task_card(task):
        date_status = get_due_date_status(task.due_date)
        category_colors = {"Общее": "#4A6FA5", "Работа": "#FF7E5F", "Личное": "#4CAF50", "Учеба": "#9C27B0"}
        category_color = category_colors.get(task.category, "#4A6FA5")

        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Checkbox(
                            value=task.completed,
                            on_change=lambda e, t=task: toggle_task(t)
                        ),
                        ft.Column([
                            ft.Text(
                                task.title,
                                size=18,
                                weight="bold",
                                color=colors['dark'] if not task.completed else colors['grey'],
                                style=ft.TextStyle(
                                    decoration=ft.TextDecoration.LINE_THROUGH if task.completed else None
                                )
                            ),
                            ft.Text(
                                task.description[:80] + "..." if task.description and len(
                                    task.description) > 80 else task.description or "",
                                size=14,
                                color=colors['grey']
                            ) if task.description else None
                        ], expand=True),
                    ]),
                    ft.Row([
                        ft.Container(
                            content=ft.Text(task.category, size=12, color=colors['white'], weight="bold"),
                            bgcolor=category_color,
                            padding=ft.padding.symmetric(horizontal=10, vertical=5),
                            border_radius=8
                        ),
                        ft.Text(date_status["text"], size=12, color=date_status["color"]),
                        ft.IconButton(
                            icon="delete",
                            icon_size=20,
                            icon_color=colors['danger'],
                            on_click=lambda e, t=task: delete_task(t),
                            tooltip="Удалить задачу"
                        )
                    ], alignment="spaceBetween")
                ], spacing=10),
                padding=15,
                on_click=lambda e: edit_task(task)
            ),
            elevation=2
        )

    def refresh_tasks():
        tasks_list.controls.clear()

        # Фильтрация задач
        filtered_tasks = tasks if selected_category == "Все" else [t for t in tasks if t.category == selected_category]

        # Сортировка
        sorted_tasks = sorted(filtered_tasks, key=lambda x: (x.completed, x.due_date or datetime.max))

        for task in sorted_tasks:
            tasks_list.controls.append(create_task_card(task))

        # счетчик обновление
        app_bar.content.controls[1].content.value = f"{len(tasks)} задач"

        tasks_list.update()
        app_bar.update()
        save_tasks()

    def add_task(e):
        nonlocal editing_task

        if not add_task_title.value.strip():
            return

        due_date = None
        if add_task_date.value.strip():
            try:
                due_date = datetime.strptime(add_task_date.value, "%d.%m.%Y")
            except:
                return

        if editing_task:
            # Редактирую существ задачу
            editing_task.title = add_task_title.value
            editing_task.description = add_task_desc.value
            editing_task.due_date = due_date
            editing_task.category = category_dropdown.value
            editing_task = None
        else:
            # Создаем новую задачу
            tasks.append(Task(
                title=add_task_title.value,
                description=add_task_desc.value,
                due_date=due_date,
                category=category_dropdown.value
            ))

        # Очищаю форму
        add_task_title.value = ""
        add_task_desc.value = ""
        add_task_date.value = ""
        category_dropdown.value = "Общее"

        add_task_title.update()
        add_task_desc.update()
        add_task_date.update()
        category_dropdown.update()

        # Перехожу к списку задач
        switch_view("tasks")
        refresh_tasks()

    def delete_task(task_to_delete):
        # Удаляем задачу
        tasks[:] = [t for t in tasks if t.id != task_to_delete.id]
        refresh_tasks()

    def toggle_task(task):
        task.completed = not task.completed
        refresh_tasks()

    def edit_task(task):
        nonlocal editing_task
        editing_task = task

        # Заполняю форму данными задачи
        add_task_title.value = task.title
        add_task_desc.value = task.description
        add_task_date.value = task.due_date.strftime("%d.%m.%Y") if task.due_date else ""
        category_dropdown.value = task.category

        switch_view("add")

    # Навигация
    def create_nav_button(icon, text, view_name):
        is_active = current_view == view_name
        return ft.Container(
            content=ft.Column([
                ft.Icon(
                    icon,
                    size=28,
                    color=colors['primary'] if is_active else colors['grey']
                ),
                ft.Text(
                    text,
                    size=12,
                    color=colors['primary'] if is_active else colors['grey'],
                    weight="bold" if is_active else None
                )
            ], horizontal_alignment="center", spacing=5),
            on_click=lambda e: switch_view(view_name),
            padding=10,
            border_radius=10,
            bgcolor=colors['primary_light'] if is_active else colors['white']
        )

    nav_bar = ft.Container(
        content=ft.Row([
            create_nav_button("home", "Задачи", "tasks"),
            create_nav_button("add", "Добавить", "add"),
            create_nav_button("bar_chart", "Статистика", "stats")
        ], alignment="spaceAround"),
        padding=15,
        bgcolor=colors['white'],
        border=ft.border.only(top=ft.border.BorderSide(2, colors['light_grey'])),
        height=80
    )

    def switch_view(view_name):
        nonlocal current_view, editing_task
        current_view = view_name

        if view_name == "tasks":
            content_area.content = ft.Column([
                ft.Row([
                    ft.Text("📁 Мои задачи", size=24, weight="bold", color=colors['primary']),
                    ft.ElevatedButton(
                        "Все задачи" if selected_category == "Все" else selected_category,
                        icon="filter_list",
                        on_click=show_category_menu,
                        bgcolor=colors['white'],
                        color=colors['primary'],
                        height=40
                    )
                ], alignment="spaceBetween"),
                ft.Container(height=10),
                tasks_list
            ], expand=True)

        elif view_name == "add":
            title_text = "✏️ Редактирование" if editing_task else "➕ Новая задача"
            button_text = "Сохранить" if editing_task else "Добавить"

            content_area.content = ft.Column([
                ft.Text(title_text, size=24, weight="bold", color=colors['primary']),
                ft.Container(height=20),
                add_task_title,
                ft.Container(height=10),
                add_task_desc,
                ft.Container(height=10),
                add_task_date,
                ft.Container(height=10),
                category_dropdown,
                ft.Container(height=30),
                ft.Row([
                    ft.ElevatedButton(
                        "Отмена",
                        on_click=lambda e: switch_view("tasks"),
                        bgcolor=colors['light_grey'],
                        color=colors['dark'],
                        width=150,
                        height=50
                    ),
                    ft.Container(width=20),
                    ft.ElevatedButton(
                        button_text,
                        on_click=add_task,
                        bgcolor=colors['primary'],
                        color=colors['white'],
                        width=150,
                        height=50
                    )
                ], alignment="center")
            ], scroll="adaptive", horizontal_alignment="center")

        elif view_name == "stats":
            total = len(tasks)
            completed = len([t for t in tasks if t.completed])
            pending = total - completed

            # Создаем статистику
            stats_content = []

            # Общая статистика
            stats_content.extend([
                ft.Text("📊 Статистика", size=24, weight="bold", color=colors['primary']),
                ft.Container(height=20),
                ft.Row([
                    ft.Container(
                        content=ft.Column([
                            ft.Text(str(total), size=32, weight="bold", color=colors['primary']),
                            ft.Text("Всего задач", size=14)
                        ], horizontal_alignment="center"),
                        padding=20,
                        bgcolor=colors['white'],
                        border_radius=15,
                        width=200,
                        border=ft.border.all(2, colors['light_grey'])
                    ),
                    ft.Container(width=20),
                    ft.Container(
                        content=ft.Column([
                            ft.Text(str(completed), size=32, weight="bold", color=colors['success']),
                            ft.Text("Выполнено", size=14)
                        ], horizontal_alignment="center"),
                        padding=20,
                        bgcolor=colors['white'],
                        border_radius=15,
                        width=200,
                        border=ft.border.all(2, colors['light_grey'])
                    )
                ], alignment="center"),
                ft.Container(height=20),
                ft.Container(
                    content=ft.Column([
                        ft.Text(str(pending), size=32, weight="bold", color=colors['warning']),  # Исправлено!
                        ft.Text("Осталось", size=14)
                    ], horizontal_alignment="center"),
                    padding=20,
                    bgcolor=colors['white'],
                    border_radius=15,
                    width=200,
                    border=ft.border.all(2, colors['light_grey'])
                ),
                ft.Container(height=30),
                ft.Text("📈 Общий прогресс", size=20, weight="bold"),
                ft.Container(height=10),
                ft.Container(
                    content=ft.ProgressBar(
                        value=completed / total if total > 0 else 0,
                        color=colors['primary'],
                        bgcolor=colors['light_grey'],
                        height=15
                    ),
                    width=600
                ),
                ft.Container(height=10),
                ft.Text(
                    f"Выполнено {completed} из {total} задач ({completed / total * 100:.0f}%)" if total > 0 else "Нет задач",
                    size=14,
                    color=colors['grey']
                )
            ])

            # Статистика по категориям (только если есть задачи)
            if total > 0:
                stats_content.extend([
                    ft.Container(height=30),
                    ft.Text("📊 По категориям", size=20, weight="bold"),
                    ft.Container(height=10),
                ])

                for cat in categories:
                    cat_tasks = [t for t in tasks if t.category == cat]
                    if cat_tasks:
                        cat_total = len(cat_tasks)
                        cat_completed = len([t for t in cat_tasks if t.completed])
                        progress = cat_completed / cat_total if cat_total > 0 else 0

                        stats_content.append(
                            ft.Container(
                                content=ft.Column([
                                    ft.Row([
                                        ft.Text(cat, size=16, weight="bold", color=colors['primary']),
                                        ft.Text(f"{cat_completed}/{cat_total}", size=14, color=colors['grey'])
                                    ], alignment="spaceBetween"),
                                    ft.Container(height=5),
                                    ft.ProgressBar(
                                        value=progress,
                                        color=colors['primary'],
                                        bgcolor=colors['light_grey'],
                                        height=8
                                    )
                                ]),
                                padding=15,
                                bgcolor=colors['white'],
                                border_radius=10,
                                border=ft.border.all(1, colors['light_grey'])
                            )
                        )
                        stats_content.append(ft.Container(height=10))

            content_area.content = ft.Column(stats_content, scroll="adaptive", horizontal_alignment="center")

        content_area.update()
        update_navigation()

    def update_navigation():
        # Обновляем навигацию
        nav_buttons = nav_bar.content.controls
        for i, button in enumerate(nav_buttons):
            is_active = (
                    (i == 0 and current_view == "tasks") or
                    (i == 1 and current_view == "add") or
                    (i == 2 and current_view == "stats")
            )
            button.bgcolor = colors['primary_light'] if is_active else colors['white']
            button.content.controls[0].color = colors['primary'] if is_active else colors['grey']
            button.content.controls[1].color = colors['primary'] if is_active else colors['grey']
            button.content.controls[1].weight = "bold" if is_active else None

        nav_bar.update()

    def show_category_menu():
        menu_items = [ft.PopupMenuItem(text="Все задачи", on_click=lambda e: filter_by_category("Все"))]
        for category in categories:
            menu_items.append(
                ft.PopupMenuItem(text=category, on_click=lambda e, cat=category: filter_by_category(cat))
            )
        page.show_menu(items=menu_items, position=ft.ControlEvent(x=100, y=150))

    def filter_by_category(category):
        nonlocal selected_category
        selected_category = category
        refresh_tasks()
        switch_view("tasks")

    # Инициализация
    load_tasks()

    # Основной макет
    main_layout = ft.Column([
        app_bar,
        ft.Container(content=content_area, expand=True),
        nav_bar
    ], spacing=0, expand=True)

    page.add(main_layout)
    switch_view("tasks")
    refresh_tasks()


if __name__ == "__main__":
    ft.app(target=main)
