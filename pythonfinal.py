import tkinter as tk
from tkinter import ttk, messagebox
import random
from datetime import datetime
from reportlab.pdfgen import canvas
import re
import sqlite3
from faker import Faker


BACKGROUND_COLOR = "#f7f7f9"
HEADER_COLOR = '#4f46e5'
BUTTON_COLOR = '#4f46e5'
FONT = ("Arial", 12)

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('bookstore.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.populate_books()
        
    def create_tables(self):
        
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            username TEXT UNIQUE,
                            password TEXT,
                            fullname TEXT,
                            email TEXT)''')
        
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS books (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            title TEXT,
                            author TEXT,
                            publish_date TEXT,
                            price REAL,
                            rental_price REAL,
                            quantity INTEGER)''')
        
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS transactions (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            operation_type TEXT,
                            book_id INTEGER,
                            customer_name TEXT,
                            phone TEXT,
                            email TEXT,
                            transaction_date TEXT,
                            price REAL,
                            FOREIGN KEY(book_id) REFERENCES books(id))''')
        
        self.conn.commit()
    
    def populate_books(self):
        fake = Faker()
        self.cursor.execute("SELECT COUNT(*) FROM books")
        count = self.cursor.fetchone()[0]
        
        if count == 0:
            books_data = []
            for _ in range(100):
                title = fake.catch_phrase()
                author = fake.name()
                publish_date = fake.date_between(start_date='-30y', end_date='today').strftime('%Y-%m-%d')
                price = round(random.uniform(5, 100), 2)
                rental_price = round(price * 0.1, 2)
                quantity = random.randint(1, 50)
                books_data.append((title, author, publish_date, price, rental_price, quantity))
            
            self.cursor.executemany('''INSERT INTO books 
                                    (title, author, publish_date, price, rental_price, quantity) 
                                    VALUES (?, ?, ?, ?, ?, ?)''', books_data)
            self.conn.commit()

    def validate_user(self, username, password):
        if username == "admin" and password == "admin":
            return (1, "admin", "admin", "Administrator", "admin@bookstore.com")
            
        self.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        return self.cursor.fetchone()
    
    def add_user(self, fullname, username, email, password):
        try:
            self.cursor.execute('''INSERT INTO users 
                                (username, password, fullname, email) 
                                VALUES (?, ?, ?, ?)''', 
                                (username, password, fullname, email))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_books(self, search_term=None):
        query = """SELECT id, title, author, publish_date, price, rental_price, quantity 
                   FROM books"""
        params = ()
        if search_term:
            query += " WHERE title LIKE ? OR author LIKE ?"
            params = (f"%{search_term}%", f"%{search_term}%")
        self.cursor.execute(query, params)
        return self.cursor.fetchall()
    
    def add_transaction(self, operation_type, book_id, customer_name, phone, email, transaction_date, price):
        self.cursor.execute('''INSERT INTO transactions 
                            (operation_type, book_id, customer_name, phone, email, transaction_date, price) 
                            VALUES (?, ?, ?, ?, ?, ?, ?)''', 
                            (operation_type, book_id, customer_name, phone, email, transaction_date, price))
        self.conn.commit()
        
    def get_transactions(self):
        self.cursor.execute("""SELECT t.operation_type, b.title, t.customer_name, 
                             t.phone, t.email, t.transaction_date, t.price 
                             FROM transactions t JOIN books b ON t.book_id = b.id 
                             ORDER BY t.transaction_date DESC""")
        return self.cursor.fetchall()
        
    def __del__(self):
        self.conn.close()

class BookstoreApp:
    def __init__(self):
        self.db = Database()
        self.root = tk.Tk()
        self.root.state('zoomed')
        self.selected_books = []  
        self.show_login()
        self.root.mainloop()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_login(self):
        self.clear_window()
        self.root.title("Bookstore & Rental System - Login")
        self.root.state('zoomed')
        self.root.configure(bg=BACKGROUND_COLOR)
        
        header = tk.Label(self.root, text="Bookstore & Rental System", bg=HEADER_COLOR,
                        fg="white", font=("Arial", 16, "bold"), pady=15)
        header.pack(fill="x")
        
        container = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        container.pack(expand=True)
        
        title_label = tk.Label(container, text="🔑 Login", bg=BACKGROUND_COLOR,
                            font=("Arial", 20, "bold"), fg=HEADER_COLOR)
        title_label.pack(pady=(0, 30))
        
        form_frame = tk.Frame(container, bg=BACKGROUND_COLOR)
        form_frame.pack()
        
        def add_field(label_text, emoji, row, show=None):
            field_frame = tk.Frame(form_frame, bg=BACKGROUND_COLOR)
            field_frame.grid(row=row, column=0, sticky="ew", pady=5)
            
            icon_label = tk.Label(field_frame, text=emoji, font=("Arial", 14), 
                                bg=BACKGROUND_COLOR, width=3, anchor="e")
            icon_label.pack(side=tk.LEFT, padx=(0, 5))
            
            label = tk.Label(field_frame, text=label_text, font=FONT,
                            bg=BACKGROUND_COLOR, anchor="w", width=15)
            label.pack(side=tk.LEFT)
            
            entry = tk.Entry(field_frame, font=FONT, width=25, show=show,
                            highlightthickness=1, highlightbackground="#cccccc",
                            highlightcolor=HEADER_COLOR)
            entry.pack(side=tk.LEFT, padx=(5, 0), ipady=3)
            return entry
        
        self.username_entry = add_field("Username", "👤", 0)
        self.password_entry = add_field("Password", "🔒", 1, show="*")
        
        btn_frame = tk.Frame(container, bg=BACKGROUND_COLOR)
        btn_frame.pack(pady=25)
        
        login_btn = tk.Button(btn_frame, text="🔑 Log In", bg=BUTTON_COLOR, fg="white",
                            font=("Arial", 12, "bold"), padx=15, pady=5,
                            command=self.login, compound=tk.LEFT)
        login_btn.pack()
        
        footer_frame = tk.Frame(container, bg=BACKGROUND_COLOR)
        footer_frame.pack(pady=10)
        
        footer_text = tk.Label(footer_frame, text="Don't have an account? ", 
                            bg=BACKGROUND_COLOR, fg="gray", font=("Arial", 10))
        footer_text.pack(side=tk.LEFT)
        
        signup_link = tk.Label(footer_frame, text="Sign Up", bg=BACKGROUND_COLOR,
                            fg="#6A1B9A", font=("Arial", 10, "underline"), 
                            cursor="hand2")
        signup_link.pack(side=tk.LEFT)
        signup_link.bind("<Button-1>", lambda e: self.show_register())
    
    def show_register(self):
        self.clear_window()
        self.root.title("Create New Account")
        self.root.configure(bg=BACKGROUND_COLOR)
        
        header = tk.Label(self.root, text="📘 Create New Account", bg=HEADER_COLOR, 
                          fg="white", font=("Arial", 16, "bold"), pady=15)
        header.pack(fill="x")
        
        main_container = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        main_container.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        form_container = tk.Frame(main_container, bg=BACKGROUND_COLOR)
        form_container.pack(expand=True)
        
        form_title = tk.Label(form_container, text="📝 Registration Form", 
                             font=("Arial", 20, "bold"), fg="#4f46e5", 
                             bg=BACKGROUND_COLOR, pady=10)
        form_title.pack()
        
        form_frame = tk.Frame(form_container, bg=BACKGROUND_COLOR, padx=20, pady=10)
        form_frame.pack()
        
        def add_field(label_text, emoji, row):
            label = tk.Label(form_frame, text=f"{emoji} {label_text}", font=FONT,
                            bg=BACKGROUND_COLOR, anchor="e")
            label.grid(row=row, column=0, pady=8, sticky="e", padx=(0, 20))
            
            entry = tk.Entry(form_frame, font=FONT, width=30,
                            show="*" if "Password" in label_text else "")
            entry.grid(row=row, column=1, pady=8, sticky="w")
            return entry
        
        self.full_name_entry = add_field("Full Name:", "👤", 0)
        self.username_entry = add_field("Username:", "🧑", 1)
        self.email_entry = add_field("Email:", "📧", 2)
        self.password_entry = add_field("Password:", "🔒", 3)
        self.confirm_password_entry = add_field("Confirm Password:", "🔒", 4)
        
        btn_frame = tk.Frame(form_container, bg=BACKGROUND_COLOR)
        btn_frame.pack(pady=20)
        
        signup_btn = tk.Button(btn_frame, text="Sign Up", bg=BUTTON_COLOR, fg="white",
                               font=("Arial", 12, "bold"), padx=20, pady=5,
                               command=self.register)
        signup_btn.pack(side=tk.LEFT, padx=10)
        
        back_btn = tk.Button(btn_frame, text="Back to Login", bg="#6c757d", fg="white",
                            font=("Arial", 12, "bold"), padx=15, pady=5,
                            command=self.show_login)
        back_btn.pack(side=tk.LEFT, padx=10)
    
    def show_library(self):
        self.clear_window()
        self.root.title("📚 Bookstore & Rental System")
        self.root.configure(background='#f9f9fb')
    
        main_container = tk.Frame(self.root, bg='#f9f9fb')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        header_frame = tk.Frame(main_container, bg='#4f46e5')
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        
        title_label = tk.Label(header_frame, text="📚 Bookstore & Rental System 📚", 
                             font=('Helvetica', 24, 'bold'), bg='#4f46e5', fg='white')
        title_label.pack(pady=15)
        
        content_frame = tk.Frame(main_container, bg='#ffffff')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        left_panel = tk.LabelFrame(content_frame, text="💼 Sales & Rental Operations",
                                 font=('Helvetica', 12, 'bold'), bg='#f3f4f6', fg='#111827')
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        form_frame = tk.Frame(left_panel, bg='#f3f4f6')
        form_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(form_frame, text="Operation Type:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=0, column=0, sticky="w", pady=5)
        self.comboOperation = ttk.Combobox(form_frame, font=('Helvetica', 12), 
                                         state="readonly", values=("Sale", "Rental"))
        self.comboOperation.grid(row=0, column=1, sticky="w", pady=5, padx=5)
        self.comboOperation.bind("<<ComboboxSelected>>", self.update_book_price)
    
        tk.Label(form_frame, text="Book Title:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=1, column=0, sticky="we", pady=5)
        self.txtBookTitle = ttk.Combobox(form_frame, font=('Helvetica', 12))
        self.txtBookTitle.grid(row=1, column=1, sticky="w", pady=5, padx=5)
        self.txtBookTitle.bind("<<ComboboxSelected>>", self.update_book_price)
        
        tk.Label(form_frame, text="Book Price:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=2, column=0, sticky="we", pady=5)
        self.txtBookPrice = tk.Entry(form_frame, font=('Helvetica', 12), state='readonly')
        self.txtBookPrice.grid(row=2, column=1, sticky="w", pady=5, padx=5)
        
        tk.Label(form_frame, text="Selected Books:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=3, column=0, sticky="we", pady=5)
        self.selected_books_list = tk.Listbox(form_frame, font=('Helvetica', 12), height=4)
        self.selected_books_list.grid(row=3, column=1, sticky="w", pady=5, padx=5)
        
        book_btn_frame = tk.Frame(form_frame, bg='#f3f4f6')
        book_btn_frame.grid(row=4, column=1, sticky="w", pady=5)
        tk.Button(book_btn_frame, text="Add Book", font=('Helvetica', 10), 
                 bg="#4f46e5", fg="white", command=self.add_book_to_transaction).pack(side=tk.LEFT, padx=5)
        tk.Button(book_btn_frame, text="Remove Book", font=('Helvetica', 10), 
                 bg="#ef4444", fg="white", command=self.remove_book_from_transaction).pack(side=tk.LEFT, padx=5)
        
        tk.Label(form_frame, text="Total Price:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=5, column=0, sticky="we", pady=5)
        self.total_price_var = tk.StringVar(value="$0.00")
        self.total_price_label = tk.Label(form_frame, textvariable=self.total_price_var, 
                                        font=('Helvetica', 12, 'bold'), bg='#f3f4f6')
        self.total_price_label.grid(row=5, column=1, sticky="w", pady=5, padx=5)
        
        tk.Label(form_frame, text="Customer Name:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=6, column=0, sticky="we", pady=5)
        self.txtCustomerName = tk.Entry(form_frame, font=('Helvetica', 12))
        self.txtCustomerName.grid(row=6, column=1, sticky="w", pady=5, padx=5)
        
        tk.Label(form_frame, text="Phone Number:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=7, column=0, sticky="we", pady=5)
        self.txtPhone = tk.Entry(form_frame, font=('Helvetica', 12))
        self.txtPhone.grid(row=7, column=1, sticky="w", pady=5, padx=5)
        
        tk.Label(form_frame, text="Email:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=8, column=0, sticky="we", pady=5)
        self.txtEmail = tk.Entry(form_frame, font=('Helvetica', 12))
        self.txtEmail.grid(row=8, column=1, sticky="w", pady=5, padx=5)
        
        tk.Label(form_frame, text="Date:", font=('Helvetica', 12), 
                bg='#f3f4f6').grid(row=9, column=0, sticky="we", pady=5)
        self.txtDate = tk.Entry(form_frame, font=('Helvetica', 12))
        self.txtDate.grid(row=9, column=1, sticky="w", pady=5, padx=5)
        self.txtDate.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        books = self.db.get_books()
        book_titles = [book[1] for book in books]
        self.txtBookTitle['values'] = book_titles
        
        right_panel = tk.LabelFrame(content_frame, text="📖 Book Details",
                                  font=('Helvetica', 12, 'bold'), bg='#f3f4f6', fg='#111827')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        search_frame = tk.Frame(right_panel, bg='#f3f4f6')
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.search_var = tk.StringVar()
        tk.Label(search_frame, text="🔍 Search:", font=('Helvetica', 12), 
                bg='#f3f4f6').pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                                   font=('Helvetica', 12))
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        tk.Button(search_frame, text="Search", font=('Helvetica', 10), 
                 bg="#4f46e5", fg="white", command=self.search_books).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Clear", font=('Helvetica', 10), 
                 bg="#ef4444", fg="white", command=self.reset_search).pack(side=tk.LEFT, padx=5)
        
        book_list_frame = tk.Frame(right_panel, bg='#f3f4f6')
        book_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.book_list = tk.Listbox(book_list_frame, font=('Helvetica', 12))
        self.book_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(book_list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.book_list.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.book_list.yview)
        
        transactions_frame = tk.Frame(main_container, bg='#ffffff')
        transactions_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.library_table = ttk.Treeview(transactions_frame, 
                                        columns=("op", "title", "name", "phone", "email", "date", "price"),
                                        show="headings", height=8)
        
        for col, text in zip(("op", "title", "name", "phone", "email", "date", "price"),
                           ("Operation", "Book Title", "Customer Name", "Phone", "Email", "Date", "Price")):
            self.library_table.heading(col, text=text)
            self.library_table.column(col, width=150, anchor=tk.W, stretch=True)
        self.library_table.column("price", width=100, anchor=tk.E)
        
        self.library_table.pack(fill=tk.BOTH, expand=True)
        
        buttons_frame = tk.Frame(main_container, bg='#ffffff')
        buttons_frame.pack(fill=tk.X, padx=10, pady=10)
        
        buttons = [
            ("Add Entry", "#4f46e5", self.add_data),
            ("Reset", "#eab308", self.reset_form),
            ("Export to PDF", "#22c55e", self.export_pdf),
            ("Logout", "#CC5500", self.logout),
            ("Exit", "#ef4444", self.exit_app)
        ]
        
        for i, (text, color, command) in enumerate(buttons):
            btn = tk.Button(buttons_frame, text=text, bg=color, fg="white",
                           font=('Helvetica', 12, 'bold'), padx=15, pady=5,
                           command=command)
            btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        self.load_books()
        self.load_transactions()
    
    def update_book_price(self, event=None):
        book_title = self.txtBookTitle.get()
        operation = self.comboOperation.get()
        if book_title and operation:
            self.db.cursor.execute("SELECT price, rental_price FROM books WHERE title=?", (book_title,))
            result = self.db.cursor.fetchone()
            if result:
                price = result[0] if operation == "Sale" else result[1]
                self.txtBookPrice.config(state='normal')
                self.txtBookPrice.delete(0, tk.END)
                self.txtBookPrice.insert(0, f"${price:.2f}")
                self.txtBookPrice.config(state='readonly')
                self.update_total_price()
    
    def update_total_price(self):
        total_price = sum(float(book[3].replace('$', '')) for book in self.selected_books)
        self.total_price_var.set(f"${total_price:.2f}")
    
    def add_book_to_transaction(self):
        book_title = self.txtBookTitle.get()
        operation = self.comboOperation.get()
        price = self.txtBookPrice.get()
        
        if not all([book_title, operation, price]):
            messagebox.showwarning("Input Error", "Please select operation type and book title!")
            return
        
        self.db.cursor.execute("SELECT id, quantity FROM books WHERE title=?", (book_title,))
        result = self.db.cursor.fetchone()
        if not result or result[1] <= 0:
            messagebox.showerror("Error", "Book not found or out of stock!")
            return
        
        book_info = (result[0], book_title, operation, price)
        if book_info not in self.selected_books:
            self.selected_books.append(book_info)
            self.selected_books_list.insert(tk.END, f"{book_title} - {operation} - {price}")
            self.txtBookTitle.set("")
            self.txtBookPrice.config(state='normal')
            self.txtBookPrice.delete(0, tk.END)
            self.txtBookPrice.config(state='readonly')
            self.update_total_price()
    
    def remove_book_from_transaction(self):
        selection = self.selected_books_list.curselection()
        if not selection:
            messagebox.showwarning("Selection Error", "Please select a book to remove!")
            return
        
        index = selection[0]
        self.selected_books.pop(index)
        self.selected_books_list.delete(index)
        self.update_total_price()
    
    def load_books(self):
        books = self.db.get_books()
        self.book_list.delete(0, tk.END)
        for book in books:
            self.book_list.insert(tk.END, f"{book[1]} by {book[2]} - ${book[4]:.2f} (Qty: {book[6]})")
    
    def load_transactions(self):
        for item in self.library_table.get_children():
            self.library_table.delete(item)
        
        transactions = self.db.get_transactions()
        for trans in transactions:
            price = f"${trans[6]:.2f}" if trans[6] is not None else "$0.00"
            self.library_table.insert("", tk.END, values=(*trans[:6], price))
    
    def reset_form(self):
        self.comboOperation.set("")
        self.txtBookTitle.set("")
        self.txtBookPrice.config(state='normal')
        self.txtBookPrice.delete(0, tk.END)
        self.txtBookPrice.config(state='readonly')
        self.selected_books = []
        self.selected_books_list.delete(0, tk.END)
        self.total_price_var.set("$0.00")
        self.txtCustomerName.delete(0, tk.END)
        self.txtPhone.delete(0, tk.END)
        self.txtEmail.delete(0, tk.END)
        self.txtDate.delete(0, tk.END)
        self.txtDate.insert(0, datetime.now().strftime("%Y-%m-%d"))
    
    def export_pdf(self):
        if not self.selected_books:
            messagebox.showerror("Missing Info", "Please add at least one book!")
            return

        customer_name = self.txtCustomerName.get()
        phone = self.txtPhone.get()
        email = self.txtEmail.get()
        date = self.txtDate.get()

        if not all([customer_name, phone, email, date]):
            messagebox.showerror("Missing Info", "Please fill all customer information fields!")
            return

        file_name = f"transaction_{random.randint(1000, 9999)}.pdf"
        c = canvas.Canvas(file_name)
        width, height = c._pagesize

        c.setFillColorRGB(0.1, 0.3, 0.6)
        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(width / 2, height - 50, "\ud83d\udcda Bookstore & Rental Receipt")

        c.setFont("Helvetica-Bold", 14)
        c.setFillColorRGB(0, 0, 0)
        c.drawString(50, height - 90, "Customer Information:")
        c.setFont("Helvetica", 12)
        c.drawString(70, height - 110, f" Name: {customer_name}")
        c.drawString(70, height - 130, f" Phone: {phone}")
        c.drawString(70, height - 150, f" Email: {email}")
        c.drawString(70, height - 170, f" Date: {date}")

        y = height - 210
        c.setFont("Helvetica-Bold", 12)
        c.setFillColorRGB(0.2, 0.2, 0.2)
        c.drawString(50, y, "Type")
        c.drawString(150, y, "Book Title")
        c.drawString(400, y, "Price")
        c.line(45, y - 5, width - 50, y - 5)

        y -= 25
        c.setFont("Helvetica", 12)
        c.setFillColorRGB(0, 0, 0)
        total_price = 0
        for book in self.selected_books:
            op_type, title, price = book[2], book[1], book[3]
            c.drawString(50, y, op_type)
            c.drawString(150, y, title)
            c.drawString(400, y, price)
            total_price += float(price.replace('$', ''))
            y -= 20
            if y < 100:
                c.showPage()
                y = height - 100

        y -= 10
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, f"\ud83d\udcb0 Total Amount: ${total_price:.2f}")

        y -= 40
        c.setFont("Helvetica-Oblique", 11)
        c.drawString(50, y, "Thank you for choosing our Bookstore & Rental System \u2764")
        c.drawString(50, y - 20, "\u00a9 2025 Bookstore App")

        c.save()
        messagebox.showinfo("Exported", f"PDF exported successfully as {file_name}")
    
    def add_data(self):
        if not self.selected_books:
            messagebox.showwarning("Input Error", "Please add at least one book!")
            return
        
        customer_name = self.txtCustomerName.get()
        phone = self.txtPhone.get()
        email = self.txtEmail.get()
        date = self.txtDate.get()
        
        if not all([customer_name, phone, email, date]):
            messagebox.showerror("Missing Info", "Please fill all customer information fields!")
            return
        
        for book_id, book_title, operation, price in self.selected_books:
            price_value = float(price.replace('$', ''))
            self.db.add_transaction(operation, book_id, customer_name, phone, email, date, price_value)
            self.library_table.insert("", tk.END, values=(
                operation, book_title, customer_name, phone, email, date, f"${price_value:.2f}"
            ))
        
        self.reset_form()
        messagebox.showinfo("Success", "Transaction added successfully!")
        self.load_transactions()
    
    def search_books(self):
        keyword = self.search_var.get().lower()
        if not keyword:
            messagebox.showwarning("Empty Search", "Please enter a search keyword.")
            return
        
        books = self.db.get_books(keyword)
        self.book_list.delete(0, tk.END)
        for book in books:
            self.book_list.insert(tk.END, f"{book[1]} by {book[2]} - ${book[4]:.2f} (Qty: {book[6]})")
    
    def reset_search(self):
        self.search_var.set("")
        self.load_books()
    
    def exit_app(self):
        confirm = messagebox.askyesno("Exit", "Are you sure you want to exit?")
        if confirm:
            self.root.destroy()
    
    def logout(self):
        confirm = messagebox.askyesno("Logout", "Do you want to logout?")
        if confirm:
            self.show_login()
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if username == "" or password == "":
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        user = self.db.validate_user(username, password)
        if user:
            self.show_library()
        else:
            messagebox.showerror("Error", "Invalid username or password")
    
    def register(self):
        full_name = self.full_name_entry.get()
        username = self.username_entry.get()
        email = self.email_entry.get()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        if not all([full_name, username, email, password, confirm_password]):
            messagebox.showerror("Error", "Please fill all fields")
            return
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messagebox.showerror("Error", "Invalid email format")
            return
        
        if len(password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters")
            return
        
        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        if self.db.add_user(full_name, username, email, password):
            messagebox.showinfo("Success", "Account created successfully!")
            self.show_login()
        else:
            messagebox.showerror("Error", "Username already exists")

if __name__ == "__main__":
    app = BookstoreApp()