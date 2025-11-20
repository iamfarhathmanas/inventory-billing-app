"""
Dashboard Analytics View
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from models.sale import Sale
from models.product import Product
from database.db_config import get_db
from utils.db_helpers import get_row_value


class DashboardView:
    """Dashboard analytics view"""
    
    def __init__(self, parent, user_id):
        self.parent = parent
        self.user_id = user_id
        self.frame = tk.Frame(parent)
        
        self.create_widgets()
        self.load_dashboard()
    
    def create_widgets(self):
        """Create dashboard widgets"""
        # Top frame for date filter
        filter_frame = tk.Frame(self.frame)
        filter_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(filter_frame, text="Date Range:", font=("Arial", 10)).pack(side="left", padx=5)
        
        tk.Label(filter_frame, text="From:", font=("Arial", 9)).pack(side="left", padx=5)
        self.start_date_entry = tk.Entry(filter_frame, font=("Arial", 9), width=12)
        self.start_date_entry.insert(0, (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        self.start_date_entry.pack(side="left", padx=5)
        
        tk.Label(filter_frame, text="To:", font=("Arial", 9)).pack(side="left", padx=5)
        self.end_date_entry = tk.Entry(filter_frame, font=("Arial", 9), width=12)
        self.end_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.end_date_entry.pack(side="left", padx=5)
        
        tk.Button(filter_frame, text="Refresh", command=self.load_dashboard,
                 bg="#3498db", fg="white", font=("Arial", 9)).pack(side="left", padx=10)
        
        # Stats frame
        stats_frame = tk.Frame(self.frame)
        stats_frame.pack(fill="x", padx=10, pady=10)
        
        # Total Sales
        self.sales_frame = tk.LabelFrame(stats_frame, text="Total Sales", font=("Arial", 10, "bold"), width=200, height=100)
        self.sales_frame.pack(side="left", padx=10, fill="both", expand=True)
        self.sales_label = tk.Label(self.sales_frame, text="₹0.00", font=("Arial", 16, "bold"), fg="#27ae60")
        self.sales_label.pack(pady=20)
        
        # Total Revenue
        self.revenue_frame = tk.LabelFrame(stats_frame, text="Total Revenue", font=("Arial", 10, "bold"), width=200, height=100)
        self.revenue_frame.pack(side="left", padx=10, fill="both", expand=True)
        self.revenue_label = tk.Label(self.revenue_frame, text="₹0.00", font=("Arial", 16, "bold"), fg="#3498db")
        self.revenue_label.pack(pady=20)
        
        # Total Stock Value
        self.stock_frame = tk.LabelFrame(stats_frame, text="Stock Value", font=("Arial", 10, "bold"), width=200, height=100)
        self.stock_frame.pack(side="left", padx=10, fill="both", expand=True)
        self.stock_label = tk.Label(self.stock_frame, text="₹0.00", font=("Arial", 16, "bold"), fg="#9b59b6")
        self.stock_label.pack(pady=20)
        
        # Low Stock Items
        self.lowstock_frame = tk.LabelFrame(stats_frame, text="Low Stock Items", font=("Arial", 10, "bold"), width=200, height=100)
        self.lowstock_frame.pack(side="left", padx=10, fill="both", expand=True)
        self.lowstock_label = tk.Label(self.lowstock_frame, text="0", font=("Arial", 16, "bold"), fg="#e74c3c")
        self.lowstock_label.pack(pady=20)
        
        # Charts frame
        charts_frame = tk.Frame(self.frame)
        charts_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Sales chart
        chart1_frame = tk.LabelFrame(charts_frame, text="Sales Trend", font=("Arial", 10, "bold"))
        chart1_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.sales_fig, self.sales_ax = plt.subplots(figsize=(6, 4))
        self.sales_canvas = FigureCanvasTkAgg(self.sales_fig, chart1_frame)
        self.sales_canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Top products chart
        chart2_frame = tk.LabelFrame(charts_frame, text="Top Products", font=("Arial", 10, "bold"))
        chart2_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.products_fig, self.products_ax = plt.subplots(figsize=(6, 4))
        self.products_canvas = FigureCanvasTkAgg(self.products_fig, chart2_frame)
        self.products_canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Bottom frame for tables
        bottom_frame = tk.Frame(self.frame)
        bottom_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Top products table
        products_table_frame = tk.LabelFrame(bottom_frame, text="Top Selling Products", font=("Arial", 10, "bold"))
        products_table_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        products_scrollbar = ttk.Scrollbar(products_table_frame)
        self.products_tree = ttk.Treeview(
            products_table_frame,
            columns=("Product", "Quantity", "Revenue"),
            show="headings",
            yscrollcommand=products_scrollbar.set
        )
        products_scrollbar.config(command=self.products_tree.yview)
        
        self.products_tree.heading("Product", text="Product Name")
        self.products_tree.heading("Quantity", text="Quantity Sold")
        self.products_tree.heading("Revenue", text="Revenue")
        
        self.products_tree.column("Product", width=200)
        self.products_tree.column("Quantity", width=120)
        self.products_tree.column("Revenue", width=120)
        
        self.products_tree.pack(side="left", fill="both", expand=True)
        products_scrollbar.pack(side="right", fill="y")
        
        # Recent sales table
        sales_table_frame = tk.LabelFrame(bottom_frame, text="Recent Sales", font=("Arial", 10, "bold"))
        sales_table_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        sales_scrollbar = ttk.Scrollbar(sales_table_frame)
        self.sales_tree = ttk.Treeview(
            sales_table_frame,
            columns=("Invoice", "Date", "Amount", "Payment"),
            show="headings",
            yscrollcommand=sales_scrollbar.set
        )
        sales_scrollbar.config(command=self.sales_tree.yview)
        
        self.sales_tree.heading("Invoice", text="Invoice #")
        self.sales_tree.heading("Date", text="Date")
        self.sales_tree.heading("Amount", text="Amount")
        self.sales_tree.heading("Payment", text="Payment Mode")
        
        self.sales_tree.column("Invoice", width=120)
        self.sales_tree.column("Date", width=120)
        self.sales_tree.column("Amount", width=100)
        self.sales_tree.column("Payment", width=100)
        
        self.sales_tree.pack(side="left", fill="both", expand=True)
        sales_scrollbar.pack(side="right", fill="y")
    
    def load_dashboard(self):
        """Load dashboard data"""
        start_date = self.start_date_entry.get()
        end_date = self.end_date_entry.get()
        
        # Load sales summary
        summary = Sale.get_sales_summary(start_date, end_date)
        if summary:
            # Handle sqlite3.Row, tuple, or dict
            total_revenue = get_row_value(summary, 'total_revenue') or get_row_value(summary, 1) or 0
            self.sales_label.config(text=f"₹{float(total_revenue):.2f}")
            self.revenue_label.config(text=f"₹{float(total_revenue):.2f}")
        
        # Load stock value
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT SUM(quantity * unit_price) as total FROM products")
        stock_result = cursor.fetchone()
        stock_value = get_row_value(stock_result, 'total') or get_row_value(stock_result, 0) or 0
        self.stock_label.config(text=f"₹{float(stock_value):.2f}")
        
        # Load low stock count
        low_stock = Product.get_low_stock()
        self.lowstock_label.config(text=str(len(low_stock)))
        
        # Load top products
        top_products = Sale.get_top_products(10, start_date, end_date)
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        for product in top_products:
            self.products_tree.insert("", "end", values=(
                product[0], product[1], f"₹{product[2]:.2f}"
            ))
        
        # Load recent sales
        recent_sales = Sale.get_all(20)
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)
        
        for sale in recent_sales:
            date_str = sale[10] if sale[10] else ""
            if isinstance(date_str, str) and len(date_str) > 10:
                date_str = date_str[:10]
            self.sales_tree.insert("", "end", values=(
                sale[1], date_str, f"₹{sale[7]:.2f}", sale[8]
            ))
        
        # Update charts
        self.update_sales_chart(start_date, end_date)
        self.update_products_chart()
    
    def update_sales_chart(self, start_date: str, end_date: str):
        """Update sales trend chart"""
        self.sales_ax.clear()
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT DATE(created_at) as date, SUM(final_amount) as total
            FROM sales
            WHERE DATE(created_at) BETWEEN ? AND ?
            GROUP BY DATE(created_at)
            ORDER BY date
        """, (start_date, end_date))
        
        data = cursor.fetchall()
        if data:
            dates = [row[0] for row in data]
            amounts = [row[1] for row in data]
            
            self.sales_ax.plot(dates, amounts, marker='o', color='#3498db', linewidth=2)
            self.sales_ax.set_xlabel('Date')
            self.sales_ax.set_ylabel('Sales (₹)')
            self.sales_ax.set_title('Sales Trend')
            self.sales_ax.tick_params(axis='x', rotation=45)
            self.sales_fig.tight_layout()
        
        self.sales_canvas.draw()
    
    def update_products_chart(self):
        """Update top products chart"""
        self.products_ax.clear()
        
        top_products = Sale.get_top_products(5)
        if top_products:
            names = [p[0][:15] + '...' if len(p[0]) > 15 else p[0] for p in top_products]
            quantities = [p[1] for p in top_products]
            
            self.products_ax.barh(names, quantities, color='#27ae60')
            self.products_ax.set_xlabel('Quantity Sold')
            self.products_ax.set_title('Top 5 Products')
            self.products_fig.tight_layout()
        
        self.products_canvas.draw()

