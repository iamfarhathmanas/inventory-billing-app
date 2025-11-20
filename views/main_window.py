"""
Main Application Window
"""
import tkinter as tk
from tkinter import ttk, messagebox
from views.inventory_view import InventoryView
from views.billing_view import BillingView
from views.dashboard_view import DashboardView
from models.user import User


class MainWindow:
    """Main application window"""
    
    def __init__(self, user):
        self.user = user
        self.window = tk.Tk()
        self.window.title("Inventory & Billing Management System")
        
        # Set larger default size and make resizable
        self.window.geometry("1400x800")
        self.window.minsize(1000, 600)  # Set minimum window size
        self.window.resizable(True, True)  # Allow resizing
        
        # Center the window on screen
        self.center_window()
        
        self.create_menu()
        self.create_widgets()
        
        # Show dashboard by default
        self.show_dashboard()
    
    def center_window(self):
        """Center the window on the screen"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.window)
        self.window.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Exit", command=self.window.quit)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Dashboard", command=self.show_dashboard)
        view_menu.add_command(label="Inventory", command=self.show_inventory)
        view_menu.add_command(label="Billing", command=self.show_billing)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Invoice History", command=self.show_invoice_history)
        if self.user.role == 'admin':
            tools_menu.add_command(label="User Management", command=self.show_user_management)
            tools_menu.add_command(label="Activity Logs", command=self.show_activity_logs)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_widgets(self):
        """Create main widgets"""
        # Top toolbar
        toolbar = tk.Frame(self.window, bg="#34495e", height=50)
        toolbar.pack(fill="x", side="top")
        
        # User info
        user_info = tk.Label(
            toolbar,
            text=f"Logged in as: {self.user.username} ({self.user.role.upper()})",
            bg="#34495e",
            fg="white",
            font=("Arial", 10, "bold")
        )
        user_info.pack(side="left", padx=10, pady=10)
        
        # Navigation buttons
        nav_frame = tk.Frame(toolbar, bg="#34495e")
        nav_frame.pack(side="right", padx=10, pady=5)
        
        tk.Button(
            nav_frame,
            text="Dashboard",
            command=self.show_dashboard,
            bg="#3498db",
            fg="white",
            font=("Arial", 9, "bold"),
            width=12
        ).pack(side="left", padx=2)
        
        tk.Button(
            nav_frame,
            text="Inventory",
            command=self.show_inventory,
            bg="#27ae60",
            fg="white",
            font=("Arial", 9, "bold"),
            width=12
        ).pack(side="left", padx=2)
        
        tk.Button(
            nav_frame,
            text="Billing",
            command=self.show_billing,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 9, "bold"),
            width=12
        ).pack(side="left", padx=2)
        
        # Main content area
        self.content_frame = tk.Frame(self.window)
        self.content_frame.pack(fill="both", expand=True)
        
        self.current_view = None
    
    def clear_content(self):
        """Clear current view"""
        if self.current_view:
            self.current_view.frame.destroy()
            self.current_view = None
    
    def show_dashboard(self):
        """Show dashboard view"""
        self.clear_content()
        self.current_view = DashboardView(self.content_frame, self.user.id)
        self.current_view.frame.pack(fill="both", expand=True)
    
    def show_inventory(self):
        """Show inventory view"""
        self.clear_content()
        self.current_view = InventoryView(self.content_frame, self.user.id)
        self.current_view.frame.pack(fill="both", expand=True)
    
    def show_billing(self):
        """Show billing view"""
        self.clear_content()
        self.current_view = BillingView(self.content_frame, self.user.id)
        self.current_view.frame.pack(fill="both", expand=True)
    
    def show_invoice_history(self):
        """Show invoice history"""
        dialog = tk.Toplevel(self.window)
        dialog.title("Invoice History")
        dialog.geometry("800x500")
        
        # Search frame
        search_frame = tk.Frame(dialog)
        search_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(search_frame, text="Invoice Number:", font=("Arial", 10)).pack(side="left", padx=5)
        invoice_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        invoice_entry.pack(side="left", padx=5)
        
        def search_invoice():
            from models.sale import Sale
            invoice_num = invoice_entry.get().strip()
            if invoice_num:
                sale = Sale.get_by_invoice_number(invoice_num)
                if sale:
                    # Show invoice details
                    details_text = f"Invoice: {sale.invoice_number}\n"
                    details_text += f"Date: {sale.created_at}\n"
                    details_text += f"Total: ₹{sale.final_amount:.2f}\n"
                    details_text += f"Payment: {sale.payment_mode}\n\nItems:\n"
                    for item in sale.items:
                        # Handle both sqlite3.Row and dict
                        if hasattr(item, 'keys'):
                            product_name = item['product_name'] if 'product_name' in item.keys() else 'N/A'
                            quantity = item['quantity'] if 'quantity' in item.keys() else 0
                            unit_price = item['unit_price'] if 'unit_price' in item.keys() else 0
                        elif isinstance(item, dict):
                            product_name = item.get('product_name', 'N/A')
                            quantity = item.get('quantity', 0)
                            unit_price = item.get('unit_price', 0)
                        else:
                            # Tuple/list - need to know column order
                            product_name = item[7] if len(item) > 7 else 'N/A'  # product_name is 8th column
                            quantity = item[3] if len(item) > 3 else 0  # quantity is 4th column
                            unit_price = item[4] if len(item) > 4 else 0  # unit_price is 5th column
                        details_text += f"- {product_name}: {quantity} x ₹{unit_price:.2f}\n"
                    messagebox.showinfo("Invoice Details", details_text)
                else:
                    messagebox.showerror("Error", "Invoice not found")
        
        tk.Button(search_frame, text="Search", command=search_invoice,
                 bg="#3498db", fg="white").pack(side="left", padx=5)
        
        # Invoice list
        tree_frame = tk.Frame(dialog)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        tree = ttk.Treeview(
            tree_frame,
            columns=("Invoice", "Date", "Customer", "Amount", "Payment"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=tree.yview)
        
        tree.heading("Invoice", text="Invoice #")
        tree.heading("Date", text="Date")
        tree.heading("Customer", text="Customer")
        tree.heading("Amount", text="Amount")
        tree.heading("Payment", text="Payment Mode")
        
        tree.column("Invoice", width=150)
        tree.column("Date", width=150)
        tree.column("Customer", width=200)
        tree.column("Amount", width=120)
        tree.column("Payment", width=120)
        
        # Load invoices
        from models.sale import Sale
        sales = Sale.get_all(100)
        for sale in sales:
            date_str = sale[10] if sale[10] else ""
            if isinstance(date_str, str) and len(date_str) > 10:
                date_str = date_str[:10]
            tree.insert("", "end", values=(
                sale[1], date_str, sale[12] or "Walk-in", f"₹{sale[7]:.2f}", sale[8]
            ))
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        def print_invoice():
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                invoice_num = item['values'][0]
                sale = Sale.get_by_invoice_number(invoice_num)
                if sale:
                    from utils.pdf_generator import generate_invoice_pdf
                    pdf_path = generate_invoice_pdf(sale)
                    messagebox.showinfo("Success", f"Invoice PDF generated:\n{pdf_path}")
        
        tk.Button(dialog, text="Generate PDF", command=print_invoice,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
    
    def show_user_management(self):
        """Show user management (admin only)"""
        if self.user.role != 'admin':
            messagebox.showerror("Error", "Access denied. Admin only.")
            return
        
        dialog = tk.Toplevel(self.window)
        dialog.title("User Management")
        dialog.geometry("600x400")
        
        # User list
        tree_frame = tk.Frame(dialog)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        tree = ttk.Treeview(
            tree_frame,
            columns=("ID", "Username", "Role", "Full Name", "Email"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=tree.yview)
        
        for col in ("ID", "Username", "Role", "Full Name", "Email"):
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        users = User.get_all()
        for user in users:
            tree.insert("", "end", values=user[:6])
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Add user button
        def add_user():
            add_dialog = tk.Toplevel(dialog)
            add_dialog.title("Add User")
            add_dialog.geometry("400x300")
            
            tk.Label(add_dialog, text="Username:", font=("Arial", 10)).grid(row=0, column=0, sticky="w", padx=10, pady=10)
            username_entry = tk.Entry(add_dialog, font=("Arial", 10), width=25)
            username_entry.grid(row=0, column=1, padx=10, pady=10)
            
            tk.Label(add_dialog, text="Password:", font=("Arial", 10)).grid(row=1, column=0, sticky="w", padx=10, pady=10)
            password_entry = tk.Entry(add_dialog, font=("Arial", 10), width=25, show="*")
            password_entry.grid(row=1, column=1, padx=10, pady=10)
            
            tk.Label(add_dialog, text="Role:", font=("Arial", 10)).grid(row=2, column=0, sticky="w", padx=10, pady=10)
            role_var = tk.StringVar(value="staff")
            tk.Radiobutton(add_dialog, text="Admin", variable=role_var, value="admin").grid(row=2, column=1, sticky="w", padx=10)
            tk.Radiobutton(add_dialog, text="Staff", variable=role_var, value="staff").grid(row=3, column=1, sticky="w", padx=10)
            
            tk.Label(add_dialog, text="Full Name:", font=("Arial", 10)).grid(row=4, column=0, sticky="w", padx=10, pady=10)
            name_entry = tk.Entry(add_dialog, font=("Arial", 10), width=25)
            name_entry.grid(row=4, column=1, padx=10, pady=10)
            
            def save_user():
                username = username_entry.get().strip()
                password = password_entry.get()
                if username and password:
                    User.create(username, password, role_var.get(), name_entry.get().strip(), None, self.user.id)
                    messagebox.showinfo("Success", "User created successfully")
                    add_dialog.destroy()
                    dialog.destroy()
                    self.show_user_management()
                else:
                    messagebox.showerror("Error", "Username and password required")
            
            tk.Button(add_dialog, text="Save", command=save_user,
                     bg="#27ae60", fg="white", font=("Arial", 10, "bold")).grid(row=5, column=0, columnspan=2, pady=20)
        
        tk.Button(dialog, text="Add User", command=add_user,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold")).pack(pady=10)
    
    def show_activity_logs(self):
        """Show activity logs (admin only)"""
        if self.user.role != 'admin':
            messagebox.showerror("Error", "Access denied. Admin only.")
            return
        
        dialog = tk.Toplevel(self.window)
        dialog.title("Activity Logs")
        dialog.geometry("900x500")
        
        tree_frame = tk.Frame(dialog)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        tree = ttk.Treeview(
            tree_frame,
            columns=("Timestamp", "User", "Action", "Table", "Details"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=tree.yview)
        
        for col in ("Timestamp", "User", "Action", "Table", "Details"):
            tree.heading(col, text=col)
        
        tree.column("Timestamp", width=150)
        tree.column("User", width=100)
        tree.column("Action", width=100)
        tree.column("Table", width=100)
        tree.column("Details", width=400)
        
        from utils.logger import get_activity_logs
        logs = get_activity_logs(200)
        for log in logs:
            tree.insert("", "end", values=(
                log[6] if len(log) > 6 else "",
                log[7] if len(log) > 7 else "",
                log[2] if len(log) > 2 else "",
                log[3] if len(log) > 3 else "",
                log[4] if len(log) > 4 else ""
            ))
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Inventory & Billing Management System
        
Version: 1.0

Features:
• Inventory Management
• Billing/POS System
• Invoice Generation (PDF)
• Dashboard Analytics
• User Authentication
• Activity Logging

Built with Python & Tkinter"""
        messagebox.showinfo("About", about_text)
    
    def run(self):
        """Run main window"""
        self.window.mainloop()

