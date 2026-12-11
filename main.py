import socket
import threading
from datetime import datetime
from random import random

from customtkinter import *


WINDOW_TITLE = 'LogiTalk'     # ЗАВДАННЯ 1: придумайте свою назву
WINDOW_SIZE = '640x480'
CHAT_TITLE = 'Чат'


# (listen_server().start() — так програма зависала), і поле називалось entry_name, а не nick_entry.
# ================== ПІДКЛЮЧЕННЯ ДО СЕРВЕРА (код з уроку) ==================
# тут потрібно ввести дані з ngrok
SERVER_HOST = "4.tcp.eu.ngrok.io"
SERVER_PORT = 13619

sock = socket.socket()

def show_text(text):
    # ЗМІНЕНО: раніше тут був простий вивід тексту в chat_box.
    # Тепер розбираємо, хто написав: сервер надсилає рядки «Ім'я: текст».
    # Якщо ім'я твоє — повідомлення твоє (справа), інакше — чуже (зліва).
    # add_message — це функція, яка малює повідомлення у ТВОЄМУ дизайні.
    my_nick = nick_entry.get().strip() or "Гість"
    for line in text.split("\n"):            # інколи сервер присилає кілька рядків разом
        if line.startswith(my_nick + ": "):
            nick_entry.after(0, add_message, my_nick, line[len(my_nick) + 2:], True)
        elif ": " in line:
            author, message = line.split(": ", 1)
            nick_entry.after(0, add_message, author, message, False)
        elif line:
            nick_entry.after(0, add_message, "Сервер", line, False)


def listen_server():
    while True:
        data = sock.recv(1024)
        if not data:
            show_text("З'єднання закрито")
            break
        show_text(data.decode().strip())


def connect():
    try:
        sock.connect((SERVER_HOST, SERVER_PORT))
    except:
        show_text("Не вдалося підключитись. Перевір адресу і порт!")
        return
    nick = nick_entry.get().strip() or "Гість"
    sock.send((nick + "\n").encode())
    nick_entry.configure(state="disabled")
    connect_button.configure(state="disabled")
    threading.Thread(target=listen_server, daemon=True).start()

def send_message(event=None):
    text = message_entry.get().strip()
    if text:
        sock.send((text + "\n").encode())   # ВИПРАВЛЕНО: було .encode("") — програма падала
        message_entry.delete(0, "end")
# ===========================================================================


# Кольори: (світла тема, темна тема). Можна писати '#RRGGBB' або назву: 'red', 'pink'
MY_BUBBLE_COLOR = ('#990099', '#990099')      # ЗАВДАННЯ 2: змініть колір моїх повідомлень
OTHER_BUBBLE_COLOR = ('#21a353', '#21a353')   # ... і чужих
MY_TEXT_COLOR = 'white'
OTHER_TEXT_COLOR = ('black', 'white')


BUBBLE_RADIUS = 25       # ЗАВДАННЯ 3: 0 = прямі кути, 25 = дуже круглі
BUTTON_RADIUS = 5
FONT_FAMILY = 'Segoe UI'    # ЗАВДАННЯ 4: спробуйте 'Comic Sans MS', 'Courier New', 'Georgia'
FONT_SIZE = 14


MENU_WIDTH = 200         # ширина бокового меню
MENU_SPEED = 55          # швидкість виїжджання меню


BOT_ENABLED = True       # False = бот мовчить
START_THEME = 'dark'     # 'dark' або 'light'
# =====================================================




class MainWindow(CTk):
   def __init__(self):
       super().__init__()
       self.title(WINDOW_TITLE)
       self.geometry(WINDOW_SIZE)
       self.minsize(360, 420)


       self.username = 'Ви'
       self.is_show_menu = False
       self.frame_width = 0


       # сітка: колонка 0 — меню, колонка 1 — чат (вона розтягується)
       self.grid_columnconfigure(1, weight=1)
       self.grid_rowconfigure(0, weight=1)


       self.build_sidebar()
       self.build_chat_area()


       self.add_message('Бот', 'Привіт! Напиши щось 👋', mine=False)


   # ---------- БОКОВЕ МЕНЮ ----------
   def build_sidebar(self):
       self.sidebar = CTkFrame(self, width=0, corner_radius=0)
       self.sidebar.grid(row=0, column=0, sticky='ns')
       self.sidebar.pack_propagate(False)


       CTkLabel(self.sidebar, text='Налаштування',
                font=(FONT_FAMILY, 16, 'bold')).pack(pady=(20, 10))


       CTkLabel(self.sidebar, text='Ваше Ім`я', font=(FONT_FAMILY, FONT_SIZE)).pack(pady=(10, 0))
       self.entry_name = CTkEntry(self.sidebar, width=160, placeholder_text='Ім`я')
       self.entry_name.pack(pady=5)
       self.entry_name.bind('<KeyRelease>', self.update_name)

       # ДОДАНО: кнопка «Увійти» — підключає до сервера з цим ім'ям (функція connect з уроку)
       self.connect_button = CTkButton(self.sidebar, width=160, text='Увійти', command=connect)
       self.connect_button.pack(pady=5)


       self.theme_menu = CTkOptionMenu(self.sidebar, width=160,
                                       values=['Темна', 'Світла'],
                                       command=self.change_theme)
       self.theme_menu.pack(side='bottom', pady=20)
       CTkLabel(self.sidebar, text='Тема', font=(FONT_FAMILY, FONT_SIZE)).pack(side='bottom')


       # ЗАВДАННЯ 5: додайте сюди список контактів (CTkLabel або CTkButton)


   def toggle_show_menu(self):
       self.is_show_menu = not self.is_show_menu
       self.animate_menu()


   def animate_menu(self):
       if self.is_show_menu:
           self.frame_width = min(self.frame_width + MENU_SPEED, MENU_WIDTH)
           done = self.frame_width >= MENU_WIDTH
       else:
           self.frame_width = max(self.frame_width - MENU_SPEED, 0)
           done = self.frame_width <= 0


       self.sidebar.configure(width=self.frame_width)
       self.btn_menu.configure(text='◀' if self.is_show_menu else '☰')
       if not done:
           self.after(15, self.animate_menu)


   def update_name(self, event=None):
       self.username = self.entry_name.get().strip() or 'Я'


   def change_theme(self, value):
       set_appearance_mode('dark' if value == 'Темна' else 'light')


   # ---------- ОБЛАСТЬ ЧАТУ ----------
   def build_chat_area(self):
       main = CTkFrame(self, corner_radius=0, fg_color='transparent')
       main.grid(row=0, column=1, sticky='nsew')
       main.grid_columnconfigure(0, weight=1)
       main.grid_rowconfigure(1, weight=1)


       # шапка
       header = CTkFrame(main, height=50, corner_radius=0)
       header.grid(row=0, column=0, sticky='ew')
       self.btn_menu = CTkButton(header, text='☰', width=36, height=36,
                                 command=self.toggle_show_menu)
       self.btn_menu.pack(side='left', padx=8, pady=7)
       CTkLabel(header, text=CHAT_TITLE,
                font=(FONT_FAMILY, 16, 'bold')).pack(side='left', padx=5)


       # ЗАВДАННЯ 6: додайте в шапку кнопку «Очистити чат»
       # підказка: у self.chat лежать всі повідомлення, кожне можна видалити через .destroy()
       #   for widget in self.chat.winfo_children():
       #       widget.destroy()


       # поле з повідомленнями (НЕ чіпайте self.chat._parent_canvas — це службова частина)
       self.chat = CTkScrollableFrame(main, corner_radius=0, fg_color='transparent')
       self.chat.grid(row=1, column=0, sticky='nsew', padx=5, pady=5)


       # нижня панель
       bottom = CTkFrame(main, height=56, corner_radius=0)
       bottom.grid(row=2, column=0, sticky='ew')
       bottom.grid_columnconfigure(0, weight=1)


       self.message_input = CTkEntry(bottom, height=38, corner_radius=BUTTON_RADIUS,
                                     font=(FONT_FAMILY, FONT_SIZE),
                                     placeholder_text='Введіть повідомлення...')
       self.message_input.grid(row=0, column=0, sticky='ew', padx=(10, 6), pady=9)
       self.message_input.bind('<Return>', lambda e: self.send_message())


       # ЗАВДАННЯ 7: додайте кнопку 😀, яка вставляє смайлик у поле:
       #   self.message_input.insert('end', '😀')


       self.send_button = CTkButton(bottom, text='▶', width=44, height=38,
                                    corner_radius=BUTTON_RADIUS, command=self.send_message)
       self.send_button.grid(row=0, column=1, padx=(0, 10), pady=9)


   # ---------- ПОВІДОМЛЕННЯ ----------
   def add_message(self, author, text, mine=True):
       """Малює одну бульбашку. mine=True — моє повідомлення (справа)."""
       row = CTkFrame(self.chat, fg_color='transparent')
       row.pack(fill='x', pady=3)


       color = MY_BUBBLE_COLOR if mine else OTHER_BUBBLE_COLOR
       text_color = MY_TEXT_COLOR if mine else OTHER_TEXT_COLOR


       bubble = CTkFrame(row, corner_radius=BUBBLE_RADIUS, fg_color=color)
       bubble.pack(side='right' if mine else 'left', padx=6)


       # ім'я автора
       CTkLabel(bubble, text=author, font=(FONT_FAMILY, 11, 'bold'),
                text_color=text_color).pack(anchor='w', padx=12, pady=(6, 0))
       # текст повідомлення
       CTkLabel(bubble, text=text, font=(FONT_FAMILY, FONT_SIZE),
                wraplength=max(160, int(self.winfo_width() * 0.55)),
                justify='left', text_color=text_color).pack(anchor='w', padx=12)
       # час
       CTkLabel(bubble, text=datetime.now().strftime('%H:%M'),
                font=(FONT_FAMILY, 10), text_color=text_color).pack(anchor='e', padx=12, pady=(0, 4))


       self.after(50, lambda: self.chat._parent_canvas.yview_moveto(1.0))


   def send_message(self):
       text = self.message_input.get().strip()
       if not text:
           return
       # ЗМІНЕНО: тепер повідомлення летить на сервер (функція send_message з уроку).
       # Сервер розсилає його всім, і тобі теж, — тоді воно з'явиться справа.
       send_message()
       # БУЛО (показ свого повідомлення одразу і відповідь бота):
       # self.add_message(self.username, text, mine=True)
       # self.message_input.delete(0, 'end')
       # if BOT_ENABLED:
       #     self.after(700, lambda: self.bot_reply(text))


   def bot_reply(self, text):
       self.add_message('Бот', f'Ти написав: {text}', mine=False)

set_appearance_mode(START_THEME)
win = MainWindow()

# ДОДАНО: «місток» — кажемо коду з уроку, як називаються елементи у твоєму вікні
nick_entry = win.entry_name          # поле з ім'ям
connect_button = win.connect_button  # кнопка «Увійти»
message_entry = win.message_input    # поле для повідомлення
add_message = win.add_message        # функція, що малює бульбашку

win.mainloop()
