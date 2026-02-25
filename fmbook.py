import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from PIL import Image, ImageTk
import os
import json
import sys
import time

class LineNumberCanvas(tk.Canvas):
    def __init__(self, *args, **kwargs):
        tk.Canvas.__init__(self, *args, **kwargs)
        self.text_widget = None

    def redraw(self, *args):
        self.delete("all")
        if not self.text_widget: return

        i = self.text_widget.index("@0,0")
        while True:
            dline = self.text_widget.dlineinfo(i)
            if dline is None: break
            y = dline[1]
            linenum = str(i).split(".")[0]
            self.create_text(35, y, anchor="ne", text=linenum, fill="#8d6e63", font=("Consolas", 12))
            i = self.text_widget.index("%s+1line" % i)

class FmBook:
    def __init__(self, root):
        self.root = root
        self.root.title("FmBook - By KiTaUc")
        self.root.geometry("1200x900")
        
        # Настройки
        self.animations_enabled = tk.BooleanVar(value=True)
        self.bg_color = "#f4e4bc"
        self.text_color = "#2c1e11"
        self.menu_bg = "#4e342e"
        self.menu_fg = "#d7ccc8"
        
        self.root.configure(bg="#1a0f0d")
        
        # Данные книги
        self.current_book_path = None
        self._init_done = False
        
        # Иконка
        try:
            self.icon_img = Image.open("fmbook_icon.png")
            self.icon_photo = ImageTk.PhotoImage(self.icon_img)
            self.root.iconphoto(False, self.icon_photo)
        except: pass

        # Главный контейнер
        self.table_frame = tk.Frame(self.root, bg="#1a0f0d")
        self.table_frame.pack(expand=True, fill='both')

        self.book_container = tk.Frame(self.table_frame, bg="#3e2723", bd=0, relief="flat")
        self.book_container.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)
        
        self.setup_styles()
        self.notebook = ttk.Notebook(self.book_container)
        self.notebook.pack(expand=True, fill='both')
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

        self.setup_menu()
        
        self.footer = tk.Label(self.root, text="FmBook — Летопись от KiTaUc", 
                               bg="#1a0f0d", fg=self.menu_fg, font=("Georgia", 10, "italic"))
        self.footer.pack(side="bottom", fill="x", pady=5)

        # Глобальные горячие клавиши (исправленные)
        self.root.bind_all("<Control-v>", self.force_paste)
        self.root.bind_all("<Control-V>", self.force_paste)
        self.root.bind_all("<Control-c>", self.force_copy)
        self.root.bind_all("<Control-C>", self.force_copy)
        self.root.bind_all("<Control-x>", self.force_cut)
        self.root.bind_all("<Control-X>", self.force_cut)
        self.root.bind_all("<Control-a>", self.force_select_all)
        self.root.bind_all("<Control-A>", self.force_select_all)
        self.root.bind_all("<Control-s>", lambda e: self.save_book())
        self.root.bind_all("<Control-S>", lambda e: self.save_book())
        self.root.bind_all("<Control-f>", lambda e: self.find_text())
        self.root.bind_all("<Control-F>", lambda e: self.find_text())

        if len(sys.argv) > 1:
            self.load_book(sys.argv[1])
        else:
            self.new_book()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TNotebook", background="#3e2723", borderwidth=0)
        style.configure("TNotebook.Tab", background="#4e342e", foreground="#d7ccc8", padding=[15, 5], font=("Georgia", 11))
        style.map("TNotebook.Tab", background=[("selected", "#f4e4bc")], foreground=[("selected", "#2c1e11")])

    def setup_menu(self):
        self.menu_bar = tk.Menu(self.root, bg=self.menu_bg, fg=self.menu_fg)
        self.root.config(menu=self.menu_bar)
        
        book_menu = tk.Menu(self.menu_bar, tearoff=0, bg=self.menu_bg, fg=self.menu_fg)
        self.menu_bar.add_cascade(label="📖 Книга", menu=book_menu)
        book_menu.add_command(label="Новая книга", command=self.new_book)
        book_menu.add_command(label="Открыть книгу (.fm)", command=self.open_book_dialog)
        book_menu.add_command(label="Сохранить книгу (Ctrl+S)", command=self.save_book)
        book_menu.add_separator()
        book_menu.add_command(label="Выход", command=self.root.quit)
        
        edit_menu = tk.Menu(self.menu_bar, tearoff=0, bg=self.menu_bg, fg=self.menu_fg)
        self.menu_bar.add_cascade(label="✒️ Правка", menu=edit_menu)
        edit_menu.add_command(label="Вырезать (Ctrl+X)", command=lambda: self.force_cut(None))
        edit_menu.add_command(label="Копировать (Ctrl+C)", command=lambda: self.force_copy(None))
        edit_menu.add_command(label="Вставить (Ctrl+V)", command=lambda: self.force_paste(None))
        edit_menu.add_command(label="Выделить всё (Ctrl+A)", command=lambda: self.force_select_all(None))
        edit_menu.add_separator()
        edit_menu.add_command(label="Найти (Ctrl+F)", command=self.find_text)
        edit_menu.add_command(label="Заменить", command=self.replace_text)
        
        chapter_menu = tk.Menu(self.menu_bar, tearoff=0, bg=self.menu_bg, fg=self.menu_fg)
        self.menu_bar.add_cascade(label="📜 Главы", menu=chapter_menu)
        chapter_menu.add_command(label="Добавить главу", command=self.add_chapter)
        chapter_menu.add_command(label="Переименовать главу", command=self.rename_chapter)
        chapter_menu.add_command(label="Удалить главу", command=self.delete_chapter)
        
        settings_menu = tk.Menu(self.menu_bar, tearoff=0, bg=self.menu_bg, fg=self.menu_fg)
        self.menu_bar.add_cascade(label="⚙️ Настройки", menu=settings_menu)
        settings_menu.add_checkbutton(label="Анимации", variable=self.animations_enabled)
        settings_menu.add_command(label="Яркость (+)", command=lambda: self.change_brightness(15))
        settings_menu.add_command(label="Яркость (-)", command=lambda: self.change_brightness(-15))

    def get_current_text_widget(self):
        try:
            current_tab = self.notebook.select()
            if current_tab:
                tab_widget = self.notebook.nametowidget(current_tab)
                return tab_widget.text_area
        except: pass
        return None

    def force_paste(self, event=None):
        widget = self.get_current_text_widget()
        if widget:
            try:
                text = self.root.clipboard_get()
                widget.insert(tk.INSERT, text)
                widget.see(tk.INSERT)
                self.update_line_numbers(widget)
            except: pass
        return "break"

    def force_copy(self, event=None):
        widget = self.get_current_text_widget()
        if widget:
            try:
                text = widget.get(tk.SEL_FIRST, tk.SEL_LAST)
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
            except: pass
        return "break"

    def force_cut(self, event=None):
        widget = self.get_current_text_widget()
        if widget:
            try:
                text = widget.get(tk.SEL_FIRST, tk.SEL_LAST)
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
                widget.delete(tk.SEL_FIRST, tk.SEL_LAST)
                self.update_line_numbers(widget)
            except: pass
        return "break"

    def force_select_all(self, event=None):
        widget = self.get_current_text_widget()
        if widget:
            widget.tag_add(tk.SEL, "1.0", tk.END)
            widget.mark_set(tk.INSERT, "1.0")
            widget.see(tk.INSERT)
        return "break"

    def update_line_numbers(self, widget):
        if hasattr(widget, 'line_canvas'):
            widget.line_canvas.redraw()

    def add_chapter(self, title=None, content=""):
        if not title:
            title = simpledialog.askstring("Глава", "Название новой главы:")
        if title:
            frame = tk.Frame(self.notebook, bg=self.bg_color)
            
            # Контейнер для текста и нумерации
            text_container = tk.Frame(frame, bg=self.bg_color)
            text_container.pack(expand=True, fill='both')
            
            line_canvas = LineNumberCanvas(text_container, width=45, bg="#e8d8b0", highlightthickness=0)
            line_canvas.pack(side="left", fill="y")
            
            text_area = tk.Text(text_container, undo=True, font=("Georgia", 14), 
                                bg=self.bg_color, fg=self.text_color,
                                insertbackground=self.text_color,
                                padx=10, pady=10, borderwidth=0)
            text_area.pack(side="left", expand=True, fill='both')
            
            line_canvas.text_widget = text_area
            text_area.line_canvas = line_canvas
            
            scrollbar = tk.Scrollbar(text_container, command=text_area.yview)
            text_area.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")
            
            # События для обновления нумерации
            text_area.bind("<KeyRelease>", lambda e: self.update_line_numbers(text_area))
            text_area.bind("<MouseWheel>", lambda e: self.update_line_numbers(text_area))
            text_area.bind("<Button-1>", lambda e: self.update_line_numbers(text_area))
            
            text_area.insert(1.0, content)
            self.notebook.add(frame, text=title)
            self.notebook.select(frame)
            frame.text_area = text_area
            self.update_line_numbers(text_area)

    def animate_page_flip(self):
        if not self.animations_enabled.get(): return
        canvas = tk.Canvas(self.book_container, bg="#d7ccc8", highlightthickness=0)
        canvas.place(relx=1, rely=0, relwidth=1, relheight=1)
        steps = 10
        for i in range(steps + 1):
            relx = 1 - (i / steps)
            canvas.place_configure(relx=relx)
            self.root.update()
            time.sleep(0.01)
        canvas.destroy()

    def animate_book_change(self, mode="close"):
        if not self.animations_enabled.get(): return
        steps = 15
        if mode == "close":
            for i in range(steps + 1):
                scale = 1 - (i / steps) * 0.5
                self.book_container.place_configure(relwidth=0.9 * scale, relheight=0.9 * scale, relx=0.5 + (i/steps)*0.5)
                self.root.update()
                time.sleep(0.01)
        else:
            for i in range(steps + 1):
                scale = (i / steps)
                self.book_container.place_configure(relwidth=0.9 * scale, relheight=0.9 * scale, relx=0.5)
                self.root.update()
                time.sleep(0.01)
            self.book_container.place_configure(relwidth=0.9, relheight=0.9, relx=0.5)

    def on_tab_change(self, event):
        if self._init_done:
            self.animate_page_flip()
        self._init_done = True
        widget = self.get_current_text_widget()
        if widget: self.update_line_numbers(widget)

    def new_book(self):
        self.animate_book_change("close")
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        self.current_book_path = None
        self.add_chapter("Пролог")
        self.animate_book_change("open")
        self.root.title("FmBook - Новая книга")

    def rename_chapter(self):
        current = self.notebook.select()
        if not current: return
        new_name = simpledialog.askstring("Глава", "Новое название:")
        if new_name:
            self.notebook.tab(current, text=new_name)

    def delete_chapter(self):
        if len(self.notebook.tabs()) <= 1:
            messagebox.showwarning("Внимание", "В книге должна быть хотя бы одна глава!")
            return
        current = self.notebook.select()
        if current and messagebox.askyesno("Удалить", "Удалить эту главу навсегда?"):
            self.notebook.forget(current)

    def save_book(self):
        if not self.current_book_path:
            path = filedialog.asksaveasfilename(defaultextension=".fm", 
                                                filetypes=[("FmBook Книга", "*.fm")])
            if not path: return
            self.current_book_path = path

        data = {"chapters": []}
        for tab_id in self.notebook.tabs():
            tab = self.notebook.nametowidget(tab_id)
            title = self.notebook.tab(tab_id, "text")
            content = tab.text_area.get(1.0, tk.END)
            data["chapters"].append({"title": title, "content": content})
        
        try:
            with open(self.current_book_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            self.root.title(f"FmBook - {os.path.basename(self.current_book_path)}")
            messagebox.showinfo("Успех", "Книга сохранена!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

    def open_book_dialog(self):
        path = filedialog.askopenfilename(filetypes=[("FmBook Книга", "*.fm")])
        if path:
            self.load_book(path)

    def load_book(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.animate_book_change("close")
            for tab in self.notebook.tabs():
                self.notebook.forget(tab)
            for ch in data.get("chapters", []):
                self.add_chapter(ch["title"], ch["content"])
            self.current_book_path = path
            self.animate_book_change("open")
            self.root.title(f"FmBook - {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть книгу: {e}")

    def find_text(self):
        widget = self.get_current_text_widget()
        if not widget: return
        q = simpledialog.askstring("Поиск", "Что ищем?")
        if q:
            widget.tag_remove('found', '1.0', tk.END)
            idx = '1.0'
            while True:
                idx = widget.search(q, idx, nocase=1, stopindex=tk.END)
                if not idx: break
                lastidx = f"{idx}+{len(q)}c"
                widget.tag_add('found', idx, lastidx)
                idx = lastidx
            widget.tag_config('found', background='#d4af37', foreground='black')

    def replace_text(self):
        widget = self.get_current_text_widget()
        if not widget: return
        s = simpledialog.askstring("Замена", "Что заменить:")
        r = simpledialog.askstring("Замена", "На что:")
        if s and r:
            content = widget.get(1.0, tk.END)
            widget.delete(1.0, tk.END)
            widget.insert(1.0, content.replace(s, r))
            self.update_line_numbers(widget)

    def change_brightness(self, delta):
        try:
            r = int(self.bg_color[1:3], 16)
            g = int(self.bg_color[3:5], 16)
            b = int(self.bg_color[5:7], 16)
            r = max(20, min(255, r + delta))
            g = max(20, min(255, g + delta))
            b = max(20, min(255, b + delta))
            self.bg_color = f"#{r:02x}{g:02x}{b:02x}"
            for tab_id in self.notebook.tabs():
                tab = self.notebook.nametowidget(tab_id)
                tab.configure(bg=self.bg_color)
                tab.text_area.configure(bg=self.bg_color)
                if (r + g + b) / 3 < 100:
                    tab.text_area.configure(fg="#f4e4bc", insertbackground="#f4e4bc")
                else:
                    tab.text_area.configure(fg="#2c1e11", insertbackground="#2c1e11")
        except: pass

if __name__ == "__main__":
    root = tk.Tk()
    app = FmBook(root)
    root.mainloop()
