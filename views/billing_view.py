"""
Billing / POS System View
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models.product import Product
from models.sale import Sale
from models.customer import Customer
from utils.pdf_generator import generate_invoice_pdf
from utils.barcode_scanner import scan_barcode_from_webcam


class BillingView:
    """Billing/POS view"""
    
    def __init__(self, parent, user_id):
        self.parent = parent
        self.user_id = user_id
        self.frame = tk.Frame(parent)
        self.cart_items = []
        self.current_customer = None
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create billing widgets"""
        # Top frame
        top_frame = tk.Frame(self.frame)
        top_frame.pack(fill="x", padx=10, pady=10)
        
        # Left side - Product search and cart
        left_frame = tk.Frame(self.frame)
        left_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        # Product search
        search_frame = tk.Frame(left_frame)
        search_frame.pack(fill="x", pady=5)
        
        tk.Label(search_frame, text="Search Product:", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 11), width=30)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_product())
        self.search_entry.bind('<Return>', lambda e: self.add_to_cart_from_search())
        
        tk.Button(search_frame, text="Scan Barcode", command=self.scan_barcode,
                 bg="#3498db", fg="white", font=("Arial", 10)).pack(side="left", padx=5)
        
        # Product list
        product_list_frame = tk.Frame(left_frame)
        product_list_frame.pack(fill="both", expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(product_list_frame)
        self.product_listbox = tk.Listbox(product_list_frame, font=("Arial", 10),
                                         yscrollcommand=scrollbar.set, height=15)
        scrollbar.config(command=self.product_listbox.yview)
        self.product_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.product_listbox.bind('<Double-1>', lambda e: self.add_to_cart())
        
        # Customer frame
        customer_frame = tk.LabelFrame(left_frame, text="Customer Details", font=("Arial", 10, "bold"))
        customer_frame.pack(fill="x", pady=5)
        
        tk.Label(customer_frame, text="Name:", font=("Arial", 9)).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.customer_name_entry = tk.Entry(customer_frame, font=("Arial", 9), width=25)
        self.customer_name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(customer_frame, text="Phone:", font=("Arial", 9)).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.customer_phone_entry = tk.Entry(customer_frame, font=("Arial", 9), width=25)
        self.customer_phone_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(customer_frame, text="GSTIN:", font=("Arial", 9)).grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.customer_gstin_entry = tk.Entry(customer_frame, font=("Arial", 9), width=25)
        self.customer_gstin_entry.grid(row=2, column=1, padx=5, pady=5)
        
        # Right side - Cart and billing
        right_frame = tk.Frame(self.frame)
        right_frame.pack(side="right", fill="both", padx=10, pady=10)
        
        # Cart
        cart_label = tk.Label(right_frame, text="Cart", font=("Arial", 12, "bold"))
        cart_label.pack(pady=5)
        
        cart_tree_frame = tk.Frame(right_frame)
        cart_tree_frame.pack(fill="both", expand=True, pady=5)
        
        cart_scrollbar = ttk.Scrollbar(cart_tree_frame)
        self.cart_tree = ttk.Treeview(
            cart_tree_frame,
            columns=("Product", "Qty", "Price", "GST%", "Disc%", "Subtotal"),
            show="headings",
            yscrollcommand=cart_scrollbar.set,
            height=12
        )
        cart_scrollbar.config(command=self.cart_tree.yview)
        
        self.cart_tree.heading("Product", text="Product")
        self.cart_tree.heading("Qty", text="Qty")
        self.cart_tree.heading("Price", text="Price")
        self.cart_tree.heading("GST%", text="GST%")
        self.cart_tree.heading("Disc%", text="Disc%")
        self.cart_tree.heading("Subtotal", text="Subtotal")
        
        self.cart_tree.column("Product", width=150)
        self.cart_tree.column("Qty", width=50)
        self.cart_tree.column("Price", width=80)
        self.cart_tree.column("GST%", width=60)
        self.cart_tree.column("Disc%", width=60)
        self.cart_tree.column("Subtotal", width=100)
        
        self.cart_tree.pack(side="left", fill="both", expand=True)
        cart_scrollbar.pack(side="right", fill="y")
        
        # Cart controls
        cart_controls = tk.Frame(right_frame)
        cart_controls.pack(fill="x", pady=5)
        
        tk.Button(cart_controls, text="Remove Item", command=self.remove_from_cart,
                 bg="#e74c3c", fg="white", font=("Arial", 9)).pack(side="left", padx=2)
        tk.Button(cart_controls, text="Clear Cart", command=self.clear_cart,
                 bg="#95a5a6", fg="white", font=("Arial", 9)).pack(side="left", padx=2)
        
        # Item edit frame
        edit_frame = tk.LabelFrame(right_frame, text="Edit Item", font=("Arial", 9))
        edit_frame.pack(fill="x", pady=5)
        
        tk.Label(edit_frame, text="Qty:", font=("Arial", 9)).grid(row=0, column=0, padx=5)
        self.edit_qty_entry = tk.Entry(edit_frame, font=("Arial", 9), width=10)
        self.edit_qty_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(edit_frame, text="Disc%:", font=("Arial", 9)).grid(row=0, column=2, padx=5)
        self.edit_disc_entry = tk.Entry(edit_frame, font=("Arial", 9), width=10)
        self.edit_disc_entry.insert(0, "0")
        self.edit_disc_entry.grid(row=0, column=3, padx=5)
        
        tk.Button(edit_frame, text="Update", command=self.update_cart_item,
                 bg="#3498db", fg="white", font=("Arial", 9)).grid(row=0, column=4, padx=5)
        
        # Summary
        summary_frame = tk.LabelFrame(right_frame, text="Bill Summary", font=("Arial", 10, "bold"))
        summary_frame.pack(fill="x", pady=5)
        
        self.subtotal_label = tk.Label(summary_frame, text="Subtotal: ₹0.00", font=("Arial", 10))
        self.subtotal_label.pack(anchor="w", padx=5, pady=2)
        
        self.discount_label = tk.Label(summary_frame, text="Discount: ₹0.00", font=("Arial", 10))
        self.discount_label.pack(anchor="w", padx=5, pady=2)
        
        self.gst_label = tk.Label(summary_frame, text="GST: ₹0.00", font=("Arial", 10))
        self.gst_label.pack(anchor="w", padx=5, pady=2)
        
        self.total_label = tk.Label(summary_frame, text="Total: ₹0.00", font=("Arial", 12, "bold"), fg="#e74c3c")
        self.total_label.pack(anchor="w", padx=5, pady=5)
        
        # Payment mode
        payment_frame = tk.Frame(right_frame)
        payment_frame.pack(fill="x", pady=5)
        
        tk.Label(payment_frame, text="Payment Mode:", font=("Arial", 10)).pack(side="left", padx=5)
        self.payment_mode = tk.StringVar(value="Cash")
        tk.Radiobutton(payment_frame, text="Cash", variable=self.payment_mode, value="Cash").pack(side="left", padx=5)
        tk.Radiobutton(payment_frame, text="UPI", variable=self.payment_mode, value="UPI").pack(side="left", padx=5)
        tk.Radiobutton(payment_frame, text="Card", variable=self.payment_mode, value="Card").pack(side="left", padx=5)
        
        # Action buttons
        action_frame = tk.Frame(right_frame)
        action_frame.pack(fill="x", pady=10)
        
        tk.Button(action_frame, text="Hold Bill", command=self.hold_bill,
                 bg="#f39c12", fg="white", font=("Arial", 10, "bold"), width=12).pack(side="left", padx=5)
        tk.Button(action_frame, text="Generate Invoice", command=self.generate_invoice,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"), width=15).pack(side="left", padx=5)
        
        self.load_products()
    
    def load_products(self):
        """Load products into listbox"""
        self.product_listbox.delete(0, tk.END)
        products = Product.get_all()
        for product in products:
            if product[5] > 0:  # Only show products with stock
                self.product_listbox.insert(tk.END, f"{product[1]} - ₹{product[7]:.2f} (Qty: {product[5]})")
    
    def search_product(self):
        """Search products"""
        query = self.search_entry.get().strip()
        if not query:
            self.load_products()
            return
        
        self.product_listbox.delete(0, tk.END)
        products = Product.search(query)
        for product in products:
            if product[5] > 0:
                self.product_listbox.insert(tk.END, f"{product[1]} - ₹{product[7]:.2f} (Qty: {product[5]})")
    
    def add_to_cart_from_search(self):
        """Add product to cart from search"""
        selection = self.product_listbox.curselection()
        if selection:
            self.add_to_cart()
    
    def add_to_cart(self):
        """Add selected product to cart"""
        selection = self.product_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product")
            return
        
        product_text = self.product_listbox.get(selection[0])
        # Extract product name (before first " - ")
        product_name = product_text.split(" - ")[0]
        
        # Find product
        products = Product.search(product_name)
        if not products:
            messagebox.showerror("Error", "Product not found")
            return
        
        product = Product.get_by_id(products[0][0])
        if not product or product.quantity <= 0:
            messagebox.showerror("Error", "Product out of stock")
            return
        
        # Check if already in cart
        for item in self.cart_items:
            if item['product_id'] == product.id:
                item['quantity'] += 1
                self.update_cart_display()
                return
        
        # Add new item
        self.cart_items.append({
            'product_id': product.id,
            'product_name': product.name,
            'quantity': 1,
            'unit_price': product.unit_price,
            'gst_percentage': product.gst_percentage,
            'discount_percentage': 0.0
        })
        self.update_cart_display()
    
    def scan_barcode(self):
        """Scan barcode and add to cart"""
        from utils.barcode_scanner import scan_barcode_from_webcam, get_barcode_error_message, BARCODE_AVAILABLE
        
        if not BARCODE_AVAILABLE:
            error_msg = get_barcode_error_message() or "Barcode scanning is not available."
            messagebox.showwarning(
                "Barcode Scanning Unavailable", 
                f"{error_msg}\n\nYou can still add products by searching or selecting from the list."
            )
            return
        
        try:
            barcode = scan_barcode_from_webcam()
        except (OSError, FileNotFoundError) as e:
            # DLL error
            error_msg = get_barcode_error_message() or "ZBar DLL library not found."
            messagebox.showerror(
                "Barcode Scanning Error", 
                f"{error_msg}\n\nYou can still add products by searching or selecting from the list."
            )
            return
        except Exception as e:
            messagebox.showerror(
                "Error", 
                f"Barcode scanning failed: {str(e)}\n\nPlease ensure:\n- Webcam is connected\n- ZBar library is installed"
            )
            return
        
        if barcode:
            product = Product.get_by_barcode(barcode)
            if product:
                if product.quantity <= 0:
                    messagebox.showerror("Error", "Product out of stock")
                    return
                
                # Check if already in cart
                for item in self.cart_items:
                    if item['product_id'] == product.id:
                        item['quantity'] += 1
                        self.update_cart_display()
                        return
                
                # Add new item
                self.cart_items.append({
                    'product_id': product.id,
                    'product_name': product.name,
                    'quantity': 1,
                    'unit_price': product.unit_price,
                    'gst_percentage': product.gst_percentage,
                    'discount_percentage': 0.0
                })
                self.update_cart_display()
                messagebox.showinfo("Success", f"Added {product.name} to cart")
            else:
                messagebox.showerror("Error", "Product not found for barcode")
        else:
            messagebox.showinfo("Info", "Barcode scanning cancelled or failed")
    
    def remove_from_cart(self):
        """Remove selected item from cart"""
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an item to remove")
            return
        
        item = self.cart_tree.item(selection[0])
        index = int(item['tags'][0]) if item['tags'] else None
        if index is not None:
            self.cart_items.pop(index)
            self.update_cart_display()
    
    def update_cart_item(self):
        """Update cart item quantity and discount"""
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an item to update")
            return
        
        try:
            item = self.cart_tree.item(selection[0])
            index = int(item['tags'][0]) if item['tags'] else None
            if index is not None:
                qty = int(self.edit_qty_entry.get() or 1)
                disc = float(self.edit_disc_entry.get() or 0)
                
                if qty <= 0:
                    messagebox.showerror("Error", "Quantity must be greater than 0")
                    return
                
                # Check stock
                product = Product.get_by_id(self.cart_items[index]['product_id'])
                if qty > product.quantity:
                    messagebox.showerror("Error", f"Insufficient stock. Available: {product.quantity}")
                    return
                
                self.cart_items[index]['quantity'] = qty
                self.cart_items[index]['discount_percentage'] = disc
                self.update_cart_display()
        except ValueError:
            messagebox.showerror("Error", "Invalid quantity or discount value")
    
    def clear_cart(self):
        """Clear cart"""
        if messagebox.askyesno("Confirm", "Clear all items from cart?"):
            self.cart_items = []
            self.update_cart_display()
    
    def update_cart_display(self):
        """Update cart treeview and summary"""
        # Clear cart tree
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        # Add items
        total_subtotal = 0
        total_discount = 0
        total_gst = 0
        
        for idx, item in enumerate(self.cart_items):
            subtotal = item['quantity'] * item['unit_price']
            discount_amount = subtotal * (item['discount_percentage'] / 100)
            subtotal_after_discount = subtotal - discount_amount
            gst_amount = subtotal_after_discount * (item['gst_percentage'] / 100)
            final_subtotal = subtotal_after_discount + gst_amount
            
            total_subtotal += subtotal
            total_discount += discount_amount
            total_gst += gst_amount
            
            self.cart_tree.insert("", "end", tags=(idx,), values=(
                item['product_name'],
                item['quantity'],
                f"₹{item['unit_price']:.2f}",
                f"{item['gst_percentage']:.2f}%",
                f"{item['discount_percentage']:.2f}%",
                f"₹{final_subtotal:.2f}"
            ))
        
        # Update summary
        final_total = total_subtotal - total_discount + total_gst
        self.subtotal_label.config(text=f"Subtotal: ₹{total_subtotal:.2f}")
        self.discount_label.config(text=f"Discount: ₹{total_discount:.2f}")
        self.gst_label.config(text=f"GST: ₹{total_gst:.2f}")
        self.total_label.config(text=f"Total: ₹{final_total:.2f}")
    
    def hold_bill(self):
        """Hold bill (save for later)"""
        if not self.cart_items:
            messagebox.showwarning("Warning", "Cart is empty")
            return
        messagebox.showinfo("Info", "Bill hold feature - To be implemented with database storage")
    
    def generate_invoice(self):
        """Generate invoice and complete sale"""
        if not self.cart_items:
            messagebox.showwarning("Warning", "Cart is empty")
            return
        
        # Calculate totals
        total_subtotal = sum(item['quantity'] * item['unit_price'] for item in self.cart_items)
        total_discount = sum(
            (item['quantity'] * item['unit_price']) * (item['discount_percentage'] / 100)
            for item in self.cart_items
        )
        subtotal_after_discount = total_subtotal - total_discount
        total_gst = sum(
            (item['quantity'] * item['unit_price'] * (1 - item['discount_percentage'] / 100)) * (item['gst_percentage'] / 100)
            for item in self.cart_items
        )
        final_total = subtotal_after_discount + total_gst
        
        # Save customer if provided
        customer_id = None
        customer_name = self.customer_name_entry.get().strip()
        if customer_name:
            customer = Customer()
            customer.name = customer_name
            customer.phone = self.customer_phone_entry.get().strip() or None
            customer.gstin = self.customer_gstin_entry.get().strip() or None
            customer_id = customer.save(self.user_id)
        
        # Create sale
        sale = Sale()
        sale.customer_id = customer_id
        sale.total_amount = total_subtotal
        sale.discount_amount = total_discount
        sale.gst_amount = total_gst
        sale.final_amount = final_total
        sale.payment_mode = self.payment_mode.get()
        
        # Prepare sale items
        sale_items = []
        for item in self.cart_items:
            subtotal = item['quantity'] * item['unit_price']
            sale_items.append({
                'product_id': item['product_id'],
                'quantity': item['quantity'],
                'unit_price': item['unit_price'],
                'gst_percentage': item['gst_percentage'],
                'discount_percentage': item['discount_percentage'],
                'subtotal': subtotal - (subtotal * item['discount_percentage'] / 100) + 
                           (subtotal * (1 - item['discount_percentage'] / 100) * item['gst_percentage'] / 100)
            })
        
        sale.save(sale_items, self.user_id)
        
        # Generate PDF
        sale_obj = Sale.get_by_invoice_number(sale.invoice_number)
        if sale_obj:
            pdf_path = generate_invoice_pdf(sale_obj)
            messagebox.showinfo("Success", f"Invoice generated successfully!\nInvoice: {sale.invoice_number}\nPDF: {pdf_path}")
        
        # Clear cart
        self.clear_cart()
        self.customer_name_entry.delete(0, tk.END)
        self.customer_phone_entry.delete(0, tk.END)
        self.customer_gstin_entry.delete(0, tk.END)

