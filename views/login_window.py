"""
Login Window
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models.user import User


class LoginWindow:
    """Login window class"""
    
    def __init__(self, on_login_success):
        self.on_login_success = on_login_success
        self.current_user = None
        
        self.window = tk.Tk()
        self.window.title("Inventory & Billing Management System - Login")
        self.window.geometry("450x350")
        self.window.resizable(False, False)
        
        # Center window
        self.window.eval('tk::PlaceWindow %s center' % self.window.winfo_pathname(self.window.winfo_id()))
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create login form widgets"""
        # Title
        title_label = tk.Label(
            self.window,
            text="Inventory & Billing\nManagement System",
            font=("Arial", 18, "bold"),
            fg="#2c3e50"
        )
        title_label.pack(pady=30)
        
        # Frame for form
        form_frame = tk.Frame(self.window)
        form_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        # Username
        tk.Label(form_frame, text="Username:", font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=10)
        self.username_entry = tk.Entry(form_frame, font=("Arial", 11), width=25)
        self.username_entry.grid(row=0, column=1, pady=10, padx=10)
        self.username_entry.focus()
        
        # Password
        tk.Label(form_frame, text="Password:", font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=10)
        self.password_entry = tk.Entry(form_frame, font=("Arial", 11), width=25, show="*")
        self.password_entry.grid(row=1, column=1, pady=10, padx=10)
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Login button
        login_btn = tk.Button(
            form_frame,
            text="Login",
            command=self.login,
            bg="#3498db",
            fg="white",
            font=("Arial", 11, "bold"),
            width=20,
            height=2,
            cursor="hand2"
        )
        login_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Default credentials hint
        hint_label = tk.Label(
            form_frame,
            text="Default: admin / admin123",
            font=("Arial", 8),
            fg="gray"
        )
        hint_label.grid(row=3, column=0, columnspan=2, pady=5)
    
    def login(self):
        """Handle login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        
        user = User.authenticate(username, password)
        if user:
            self.current_user = user
            self.window.destroy()
            self.on_login_success(user)
        else:
            messagebox.showerror("Error", "Invalid username or password")
            self.password_entry.delete(0, tk.END)
    
    def run(self):
        """Run login window"""
        self.window.mainloop()

