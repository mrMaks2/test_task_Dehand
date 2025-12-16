from aiogram.fsm.state import StatesGroup, State
from aiogram_dialog import Window, Dialog
from aiogram_dialog.widgets.text import Const, Format
from aiogram_dialog.widgets.kbd import Button, Row
from aiogram_dialog.widgets.input import TextInput
import logging

logger = logging.getLogger(__name__)

class StartSG(StatesGroup):
    """Группа состояний для диалога создания задачи"""
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_category = State()
    waiting_for_priority = State()
    waiting_for_due_date = State()

class TaskSG(StatesGroup):
    """Группа состояний для просмотра задач"""
    list_tasks = State()
    view_task = State()

# Окно ввода названия задачи
title_window = Window(
    Const("📝 Введите название задачи:"),
    TextInput(
        id="title_input",
        on_success=lambda event, widget, manager, data: None,
    ),
    state=StartSG.waiting_for_title,
)

# Окно ввода описания
description_window = Window(
    Const("📋 Введите описание задачи (или нажмите Пропустить):"),
    TextInput(
        id="description_input",
        on_success=lambda event, widget, manager, data: None,
    ),
    Row(
        Button(
            Const("Пропустить"),
            id="skip_description",
            on_click=lambda event, widget, manager: None,
        ),
    ),
    state=StartSG.waiting_for_description,
)

# Диалог создания задачи
task_dialog = Dialog(
    title_window,
    description_window,
)

# Диалог списка задач
tasks_list_dialog = Dialog(
    Window(
        Const("📋 Ваши задачи:"),
        state=TaskSG.list_tasks,
    ),
    Window(
        Format("Задача {dialog_data[task_title]}"),
        state=TaskSG.view_task,
    ),
)