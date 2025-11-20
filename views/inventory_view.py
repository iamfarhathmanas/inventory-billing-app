"""
Inventory Management View
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from datetime import datetime
from models.product import Product
from models.category import Category


class InventoryView:
    """Inventory management view"""
    
    def __init__(self, parent, user_id):
        self.parent = parent
        self.user_id = user_id
        self.frame = tk.Frame(parent)
        self.current_product = None
        
        self.create_widgets()
        self.load_products()
        self.load_categories()
    
    def create_widgets(self):
        """Create inventory management widgets"""
        # Top frame for buttons
        top_frame = tk.Frame(self.frame)
        top_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(top_frame, text="Add Product", command=self.add_product,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        tk.Button(top_frame, text="Edit Product", command=self.edit_product,
                 bg="#3498db", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        tk.Button(top_frame, text="Delete Product", command=self.delete_product,
                 bg="#e74c3c", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        tk.Button(top_frame, text="Manage Categories", command=self.manage_categories,
                 bg="#9b59b6", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        tk.Button(top_frame, text="Import CSV", command=self.import_csv,
                 bg="#f39c12", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        tk.Button(top_frame, text="Export CSV", command=self.export_csv,
                 bg="#16a085", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        tk.Button(top_frame, text="Low Stock Alert", command=self.show_low_stock,
                 bg="#e67e22", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        
        # Search frame
        search_frame = tk.Frame(self.frame)
        search_frame.pack(fill="x", padx=10, pady=5)
        tk.Label(search_frame, text="Search:", font=("Arial", 10)).pack(side="left", padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_products())
        
        # Products treeview
        tree_frame = tk.Frame(self.frame)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        scrollbar_y = ttk.Scrollbar(tree_frame, orient="vertical")
        scrollbar_x = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=("ID", "Name", "Barcode", "Category", "Quantity", "Price", "GST%", "Min Stock"),
            show="headings",
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        # Configure columns
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Product Name")
        self.tree.heading("Barcode", text="Barcode")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Price", text="Unit Price")
        self.tree.heading("GST%", text="GST %")
        self.tree.heading("Min Stock", text="Min Stock")
        
        self.tree.column("ID", width=50)
        self.tree.column("Name", width=200)
        self.tree.column("Barcode", width=120)
        self.tree.column("Category", width=120)
        self.tree.column("Quantity", width=80)
        self.tree.column("Price", width=100)
        self.tree.column("GST%", width=80)
        self.tree.column("Min Stock", width=80)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")
        
        self.tree.bind('<Double-1>', lambda e: self.edit_product())
    
    def load_products(self):
        """Load products into treeview"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        products = Product.get_all()
        for product in products:
            self.tree.insert("", "end", values=(
                product[0], product[1], product[2] or "",
                product[13] or "Uncategorized", product[5], f"₹{product[7]:.2f}",
                f"{product[8]:.2f}%", product[6]
            ))
    
    def load_categories(self):
        """Load categories for combobox"""
        self.categories = Category.get_all()
        self.category_dict = {cat[1]: cat[0] for cat in self.categories}
    
    def search_products(self):
        """Search products"""
        query = self.search_entry.get().strip()
        if not query:
            self.load_products()
            return
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        products = Product.search(query)
        for product in products:
            self.tree.insert("", "end", values=(
                product[0], product[1], product[2] or "",
                product[13] or "Uncategorized", product[5], f"₹{product[7]:.2f}",
                f"{product[8]:.2f}%", product[6]
            ))
    
    def add_product(self):
        """Open add product dialog"""
        self.product_dialog(None)
    
    def edit_product(self):
        """Open edit product dialog"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product to edit")
            return
        
        item = self.tree.item(selection[0])
        product_id = item['values'][0]
        product = Product.get_by_id(product_id)
        if product:
            self.product_dialog(product)
    
    def delete_product(self):
        """Delete selected product"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product to delete")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this product?"):
            item = self.tree.item(selection[0])
            product_id = item['values'][0]
            product = Product.get_by_id(product_id)
            if product:
                product.delete(self.user_id)
                self.load_products()
                messagebox.showinfo("Success", "Product deleted successfully")
    
    def product_dialog(self, product: Product = None):
        """Product add/edit dialog"""
        dialog = tk.Toplevel(self.frame)
        dialog.title("Add Product" if not product else "Edit Product")
        dialog.geometry("500x600")
        dialog.resizable(False, False)
        
        # Form fields
        tk.Label(dialog, text="Product Name *:", font=("Arial", 10)).grid(row=0, column=0, sticky="w", padx=10, pady=10)
        name_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Barcode:", font=("Arial", 10)).grid(row=1, column=0, sticky="w", padx=10, pady=10)
        barcode_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        barcode_entry.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Category:", font=("Arial", 10)).grid(row=2, column=0, sticky="w", padx=10, pady=10)
        category_combo = ttk.Combobox(dialog, font=("Arial", 10), width=27, state="readonly")
        category_combo['values'] = [cat[1] for cat in self.categories]
        category_combo.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Description:", font=("Arial", 10)).grid(row=3, column=0, sticky="w", padx=10, pady=10)
        desc_text = tk.Text(dialog, font=("Arial", 10), width=30, height=3)
        desc_text.grid(row=3, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Quantity *:", font=("Arial", 10)).grid(row=4, column=0, sticky="w", padx=10, pady=10)
        qty_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        qty_entry.grid(row=4, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Min Stock Level *:", font=("Arial", 10)).grid(row=5, column=0, sticky="w", padx=10, pady=10)
        min_stock_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        min_stock_entry.insert(0, "10")
        min_stock_entry.grid(row=5, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Unit Price *:", font=("Arial", 10)).grid(row=6, column=0, sticky="w", padx=10, pady=10)
        price_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        price_entry.grid(row=6, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="GST %:", font=("Arial", 10)).grid(row=7, column=0, sticky="w", padx=10, pady=10)
        gst_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        gst_entry.insert(0, "0")
        gst_entry.grid(row=7, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Batch Number:", font=("Arial", 10)).grid(row=8, column=0, sticky="w", padx=10, pady=10)
        batch_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        batch_entry.grid(row=8, column=1, padx=10, pady=10)
        
        tk.Label(dialog, text="Expiry Date (YYYY-MM-DD):", font=("Arial", 10)).grid(row=9, column=0, sticky="w", padx=10, pady=10)
        expiry_entry = tk.Entry(dialog, font=("Arial", 10), width=30)
        expiry_entry.grid(row=9, column=1, padx=10, pady=10)
        
        # Fill form if editing
        if product:
            name_entry.insert(0, product.name or "")
            barcode_entry.insert(0, product.barcode or "")
            if product.category_id:
                cat_name = next((cat[1] for cat in self.categories if cat[0] == product.category_id), "")
                category_combo.set(cat_name)
            desc_text.insert("1.0", product.description or "")
            qty_entry.insert(0, str(product.quantity))
            min_stock_entry.insert(0, str(product.min_stock_level))
            price_entry.insert(0, str(product.unit_price))
            gst_entry.insert(0, str(product.gst_percentage))
            batch_entry.insert(0, product.batch_number or "")
            expiry_entry.insert(0, product.expiry_date or "")
        
        def save_product():
            try:
                name = name_entry.get().strip()
                if not name:
                    messagebox.showerror("Error", "Product name is required")
                    return
                
                category_name = category_combo.get()
                category_id = self.category_dict.get(category_name) if category_name else None
                
                product_obj = product if product else Product()
                product_obj.name = name
                product_obj.barcode = barcode_entry.get().strip() or None
                product_obj.category_id = category_id
                product_obj.description = desc_text.get("1.0", tk.END).strip()
                product_obj.quantity = int(qty_entry.get() or 0)
                product_obj.min_stock_level = int(min_stock_entry.get() or 10)
                product_obj.unit_price = float(price_entry.get() or 0)
                product_obj.gst_percentage = float(gst_entry.get() or 0)
                product_obj.batch_number = batch_entry.get().strip() or None
                product_obj.expiry_date = expiry_entry.get().strip() or None
                
                product_obj.save(self.user_id)
                self.load_products()
                dialog.destroy()
                messagebox.showinfo("Success", "Product saved successfully")
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid input: {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"Error saving product: {str(e)}")
        
        tk.Button(dialog, text="Save", command=save_product,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                 width=15).grid(row=10, column=0, columnspan=2, pady=20)
    
    def manage_categories(self):
        """Manage categories dialog"""
        dialog = tk.Toplevel(self.frame)
        dialog.title("Manage Categories")
        dialog.geometry("400x400")
        
        # Category list
        list_frame = tk.Frame(dialog)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        category_listbox = tk.Listbox(list_frame, font=("Arial", 10))
        category_listbox.pack(fill="both", expand=True)
        
        for cat in self.categories:
            category_listbox.insert(tk.END, cat[1])
        
        # Form
        form_frame = tk.Frame(dialog)
        form_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(form_frame, text="Category Name:", font=("Arial", 10)).pack(side="left", padx=5)
        cat_name_entry = tk.Entry(form_frame, font=("Arial", 10), width=20)
        cat_name_entry.pack(side="left", padx=5)
        
        def add_category():
            name = cat_name_entry.get().strip()
            if name:
                category = Category(name=name)
                category.save(self.user_id)
                self.load_categories()
                category_listbox.insert(tk.END, name)
                cat_name_entry.delete(0, tk.END)
        
        def delete_category():
            selection = category_listbox.curselection()
            if selection:
                cat_name = category_listbox.get(selection[0])
                category = next((Category(id=cat[0], name=cat[1]) for cat in self.categories if cat[1] == cat_name), None)
                if category:
                    category.delete(self.user_id)
                    self.load_categories()
                    category_listbox.delete(selection[0])
        
        tk.Button(form_frame, text="Add", command=add_category,
                 bg="#27ae60", fg="white").pack(side="left", padx=5)
        tk.Button(form_frame, text="Delete", command=delete_category,
                 bg="#e74c3c", fg="white").pack(side="left", padx=5)
    
    def import_csv(self):
        """Import products from CSV"""
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                count = 0
                for row in reader:
                    try:
                        product = Product()
                        product.name = row.get('name', '').strip()
                        product.barcode = row.get('barcode', '').strip() or None
                        product.quantity = int(row.get('quantity', 0))
                        product.min_stock_level = int(row.get('min_stock_level', 10))
                        product.unit_price = float(row.get('unit_price', 0))
                        product.gst_percentage = float(row.get('gst_percentage', 0))
                        product.description = row.get('description', '').strip()
                        product.batch_number = row.get('batch_number', '').strip() or None
                        product.expiry_date = row.get('expiry_date', '').strip() or None
                        
                        # Category
                        cat_name = row.get('category', '').strip()
                        if cat_name:
                            category_id = self.category_dict.get(cat_name)
                            if not category_id:
                                # Create category if doesn't exist
                                cat = Category(name=cat_name)
                                cat.save(self.user_id)
                                self.load_categories()
                                category_id = self.category_dict.get(cat_name)
                            product.category_id = category_id
                        
                        product.save(self.user_id)
                        count += 1
                    except Exception as e:
                        print(f"Error importing row: {e}")
                        continue
                
                self.load_products()
                messagebox.showinfo("Success", f"Imported {count} products successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Error importing CSV: {str(e)}")
    
    def export_csv(self):
        """Export products to CSV"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not file_path:
            return
        
        try:
            products = Product.get_all()
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['name', 'barcode', 'category', 'quantity', 'min_stock_level',
                               'unit_price', 'gst_percentage', 'description', 'batch_number', 'expiry_date'])
                for product in products:
                    writer.writerow([
                        product[1], product[2] or '', product[13] or '',
                        product[5], product[6], product[7], product[8],
                        product[4] or '', product[9] or '', product[10] or ''
                    ])
            messagebox.showinfo("Success", "Products exported successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting CSV: {str(e)}")
    
    def show_low_stock(self):
        """Show low stock alert"""
        low_stock_products = Product.get_low_stock()
        
        dialog = tk.Toplevel(self.frame)
        dialog.title("Low Stock Alert")
        dialog.geometry("600x400")
        
        tree = ttk.Treeview(dialog, columns=("Name", "Current Qty", "Min Level", "Category"),
                           show="headings")
        tree.heading("Name", text="Product Name")
        tree.heading("Current Qty", text="Current Quantity")
        tree.heading("Min Level", text="Min Stock Level")
        tree.heading("Category", text="Category")
        
        tree.column("Name", width=200)
        tree.column("Current Qty", width=120)
        tree.column("Min Level", width=120)
        tree.column("Category", width=150)
        
        for product in low_stock_products:
            tree.insert("", "end", values=(
                product[1], product[5], product[6], product[13] or "Uncategorized"
            ))
        
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        if not low_stock_products:
            messagebox.showinfo("Info", "No products with low stock")

