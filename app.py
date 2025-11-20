# bookcircle_gui_full.py
# Full BookCircle GUI: CRUD + Query Templates + Users + Functions/Procedures/Triggers
# Fixed trigger tests (avoids duplicate-review errors), fixed procedure calls, safe displays
#
# Requirements:
#   pip install mysql-connector-python
#   Python 3.8+
#
# Run:
#   python bookcircle_gui_full.py

import time
import mysql.connector as mc
from tkinter import *
from tkinter import ttk, messagebox, simpledialog

# ---------- Visual helpers ----------
def apply_dark_theme(root):
    root.configure(bg="#111111")
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure("TLabel", background="#111111", foreground="#eaeaea", font=("Arial", 10))
    style.configure("TButton", background="#2b2b2b", foreground="#eaeaea", padding=6)
    style.map("TButton", background=[("active", "#3a3a3a")], foreground=[("active", "#ffffff")])
    style.configure("TEntry", fieldbackground="#222222", foreground="#eaeaea")
    style.configure("TCombobox", fieldbackground="#222222", background="#222222", foreground="#eaeaea")
    style.configure("Treeview", background="#161616", foreground="#ddd", fieldbackground="#161616", rowheight=20)
    style.map("Treeview", background=[("selected", "#2a6bd6")], foreground=[("selected", "#fff")])
    style.configure("TFrame", background="#111111")
    style.configure("TLabelframe", background="#111111", foreground="#eaeaea")
    style.configure("TLabelframe.Label", background="#111111", foreground="#eaeaea")


# ---------- Main App ----------
class DBApp(Tk):
    def __init__(self):
        super().__init__()
        self.title("BookCircle Database GUI — Full")
        self.geometry("1280x820")
        apply_dark_theme(self)

        # DB connection
        self.conn = None
        self.cursor = None

        # UI state
        self.current_table = None
        self.columns = []

        # Build UI
        self.make_conn_frame()
        self.make_tabs()

    # ---------- Connection Frame ----------
    def make_conn_frame(self):
        frm = ttk.LabelFrame(self, text="MySQL Connection")
        frm.pack(fill=X, padx=12, pady=8)

        self.host = self.make_entry(frm, "Host", "localhost")
        self.port = self.make_entry(frm, "Port", "3306")
        self.user = self.make_entry(frm, "User", "root")
        self.password = self.make_entry(frm, "Password", show="*")
        self.dbname = self.make_entry(frm, "Database", "bookcircle_db")

        ttk.Button(frm, text="Connect", command=self.connect_db).pack(side=LEFT, padx=8)
        self.status = ttk.Label(frm, text="Not Connected")
        self.status.pack(side=LEFT, padx=10)

    def make_entry(self, parent, label, default="", show=None):
        f = Frame(parent, bg="#111111")
        f.pack(side=LEFT, padx=6)
        lbl = ttk.Label(f, text=label)
        lbl.pack(anchor=W)
        e = ttk.Entry(f, width=16, show=show)
        e.pack()
        e.insert(0, default)
        return e

    def connect_db(self):
        try:
            self.conn = mc.connect(
                host=self.host.get(),
                port=int(self.port.get()),
                user=self.user.get(),
                password=self.password.get(),
                database=self.dbname.get()
            )
            # use dictionary cursor to get columns by name
            self.cursor = self.conn.cursor(dictionary=True)
            self.status.config(text="Connected ✅")
            self.load_tables()
            messagebox.showinfo("Success", "Connected to database!")
        except Exception as e:
            messagebox.showerror("Connection Failed", str(e))

    # ---------- Tabs ----------
    def make_tabs(self):
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill=BOTH, expand=True, padx=8, pady=8)

        # CRUD tab
        self.tab_crud = Frame(self.tabs, bg="#111111")
        self.tabs.add(self.tab_crud, text="CRUD Operations")
        self.build_crud_tab()

        # Query Templates tab (JOIN / AGGREGATE / NESTED)
        self.tab_templates = Frame(self.tabs, bg="#111111")
        self.tabs.add(self.tab_templates, text="Query Templates")
        self.build_templates_tab()

        # Users tab
        self.tab_users = Frame(self.tabs, bg="#111111")
        self.tabs.add(self.tab_users, text="Users & Privileges")
        self.make_user_tab()

        # Functions / Procedures / Triggers tab
        self.tab_fpt = Frame(self.tabs, bg="#111111")
        self.tabs.add(self.tab_fpt, text="Functions / Procedures / Triggers")
        self.make_fpt_tab()

    # ---------- CRUD Tab ----------
    def build_crud_tab(self):
        top = Frame(self.tab_crud, bg="#111111")
        top.pack(fill=X, padx=6, pady=6)

        ttk.Label(top, text="Select Table:").pack(side=LEFT, padx=6)
        self.table_dropdown = ttk.Combobox(top, state="readonly", width=40)
        self.table_dropdown.pack(side=LEFT, padx=6)
        self.table_dropdown.bind("<<ComboboxSelected>>", self.load_table_data)

        ttk.Button(top, text="Refresh", command=self.load_tables).pack(side=LEFT, padx=6)

        # Tree view
        self.tree = ttk.Treeview(self.tab_crud)
        self.tree.pack(fill=BOTH, expand=True, padx=10, pady=8)

        btns = Frame(self.tab_crud, bg="#111111")
        btns.pack(pady=6)
        ttk.Button(btns, text="Add Row", command=self.add_row_ui).pack(side=LEFT, padx=6)
        ttk.Button(btns, text="Update Row", command=self.update_row_ui).pack(side=LEFT, padx=6)
        ttk.Button(btns, text="Delete Row", command=self.delete_row).pack(side=LEFT, padx=6)

    def load_tables(self):
        if not self.cursor:
            return
        try:
            self.cursor.execute("SHOW TABLES;")
            rows = self.cursor.fetchall()
            tables = [list(r.values())[0] for r in rows]
            self.table_dropdown["values"] = tables
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def load_table_data(self, event=None):
        t = self.table_dropdown.get()
        if not t:
            return
        self.current_table = t
        try:
            self.cursor.execute(f"DESCRIBE `{t}`")
            desc = self.cursor.fetchall()
            self.columns = [r["Field"] for r in desc]

            self.tree.delete(*self.tree.get_children())
            self.tree["columns"] = self.columns
            self.tree["show"] = "headings"
            for col in self.columns:
                self.tree.heading(col, text=col)

            self.cursor.execute(f"SELECT * FROM `{t}`")
            rows = self.cursor.fetchall()
            for r in rows:
                self.tree.insert("", END, values=list(r.values()))
        except Exception as e:
            messagebox.showerror("Error loading table", str(e))

    # Row popups
    def form_popup(self, title, submit_action, initial=None):
        win = Toplevel(self)
        win.title(title)
        win.configure(bg="#111111")
        entries = []
        for i, col in enumerate(self.columns):
            l = ttk.Label(win, text=col)
            l.grid(row=i, column=0, padx=8, pady=6, sticky=W)
            ent = ttk.Entry(win, width=50)
            ent.grid(row=i, column=1, padx=8, pady=6)
            if initial:
                ent.insert(0, initial[i])
            entries.append(ent)
        btn = ttk.Button(win, text="Submit", command=lambda: (submit_action(entries), win.destroy()))
        btn.grid(row=len(self.columns), column=0, columnspan=2, pady=10)

    def add_row_ui(self):
        if not self.columns:
            return messagebox.showwarning("Warning", "Select a table first.")
        self.form_popup("Add Row", self.insert_row)

    def update_row_ui(self):
        selection = self.tree.focus()
        if not selection:
            return messagebox.showwarning("Warning", "Select a row first.")
        row = self.tree.item(selection)["values"]
        self.form_popup("Update Row", self.update_row, row)

    def insert_row(self, entries):
        try:
            values = [e.get() for e in entries]
            # assume first column is PK autoincrement -> skip it
            cols = self.columns[1:]
            vals = [None if v == "" else v for v in values[1:]]
            placeholders = ",".join(["%s"] * len(vals))
            col_list = ",".join([f"`{c}`" for c in cols])
            sql = f"INSERT INTO `{self.current_table}` ({col_list}) VALUES ({placeholders})"
            self.cursor.execute(sql, vals)
            self.conn.commit()
            self.load_table_data()
        except Exception as e:
            messagebox.showerror("Insert Error", str(e))

    def update_row(self, entries):
        try:
            values = [e.get() for e in entries]
            pk = self.columns[0]
            pk_val = values[0]
            set_cols = [f"`{col}`=%s" for col in self.columns[1:]]
            sql = f"UPDATE `{self.current_table}` SET {', '.join(set_cols)} WHERE `{pk}`=%s"
            params = [None if v == "" else v for v in values[1:]] + [pk_val]
            self.cursor.execute(sql, params)
            self.conn.commit()
            self.load_table_data()
        except Exception as e:
            messagebox.showerror("Update Error", str(e))

    def delete_row(self):
        selection = self.tree.focus()
        if not selection:
            return
        try:
            pk = self.columns[0]
            pk_val = self.tree.item(selection)["values"][0]
            self.cursor.execute(f"DELETE FROM `{self.current_table}` WHERE `{pk}`=%s", (pk_val,))
            self.conn.commit()
            self.load_table_data()
        except Exception as e:
            messagebox.showerror("Delete Error", str(e))

    # ---------- Query Templates tab ----------
    def build_templates_tab(self):
        Label(self.tab_templates, text="Query Templates — JOIN / AGGREGATE / NESTED", bg="#111111", fg="#eaeaea", font=("Arial", 13, "bold")).pack(pady=8)

        container = Frame(self.tab_templates, bg="#111111")
        container.pack(fill=X, padx=8)

        # JOINs Frame
        join_frame = ttk.LabelFrame(container, text="JOIN Queries (prebuilt)")
        join_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=6, pady=6)

        join_btns = [
            ("Books with Authors", self.q_books_with_authors),
            ("Books with Categories + Tags", self.q_books_with_categories_tags),
            ("Borrows with Book + Borrower Details", self.q_borrows_with_details),
            ("Club Members with Club Names", self.q_club_members),
            ("Reviews with Members + Books", self.q_reviews_with_members_books),
            ("Wishlist books with Member Names", self.q_wishlist_books_members)
        ]
        for (t, cmd) in join_btns:
            ttk.Button(join_frame, text=t, command=cmd).pack(fill=X, padx=6, pady=4)

        # AGGREGATE Frame
        agg_frame = ttk.LabelFrame(container, text="Aggregate Queries (prebuilt)")
        agg_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=6, pady=6)

        agg_btns = [
            ("Top 5 Most Borrowed Books", self.q_top_borrowed_books),
            ("Monthly Transactions Summary", self.q_monthly_transactions),
            ("Average Rating per Book", self.q_avg_rating_per_book),
            ("Borrow Count per Member", self.q_borrow_count_per_member),
            ("Books Borrowed per Category", self.q_books_borrowed_per_category),
            ("Total Members per Club", self.q_total_members_per_club)
        ]
        for (t, cmd) in agg_btns:
            ttk.Button(agg_frame, text=t, command=cmd).pack(fill=X, padx=6, pady=4)

        # NESTED Frame
        nested_frame = ttk.LabelFrame(container, text="Nested / Subquery Queries (prebuilt)")
        nested_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=6, pady=6)

        nested_btns = [
            ("Books with rating > overall average", self.q_books_rating_above_avg),
            ("Members who borrowed more than average", self.q_members_borrowed_more_than_avg),
            ("Books never borrowed", self.q_books_never_borrowed),
            ("Members who never borrowed", self.q_members_never_borrowed),
            ("Books borrowed by member (prompt id)", self.q_books_borrowed_by_member),
            ("Books with above-average late fines", self.q_books_above_avg_late_fines)
        ]
        for (t, cmd) in nested_btns:
            ttk.Button(nested_frame, text=t, command=cmd).pack(fill=X, padx=6, pady=4)

        # Result area
        bottom = Frame(self.tab_templates, bg="#111111")
        bottom.pack(fill=BOTH, expand=True, padx=8, pady=8)
        self.template_result_tree = ttk.Treeview(bottom)
        self.template_result_tree.pack(fill=BOTH, expand=True)

    # ---------- Query execution helper ----------
    def display_rows_in_tree(self, rows, tree_widget):
        if not rows:
            messagebox.showinfo("Result", "Query executed — no rows returned.")
            # clear tree
            tree_widget["columns"] = []
            tree_widget.delete(*tree_widget.get_children())
            return
        cols = list(rows[0].keys())
        tree_widget["columns"] = cols
        tree_widget["show"] = "headings"
        for c in cols:
            tree_widget.heading(c, text=c)
        tree_widget.delete(*tree_widget.get_children())
        for r in rows:
            tree_widget.insert("", END, values=list(r.values()))

    def safe_execute_fetch(self, sql, params=None):
        if not self.cursor:
            messagebox.showwarning("Not connected", "Connect to DB first.")
            return None
        try:
            if params:
                self.cursor.execute(sql, params)
            else:
                self.cursor.execute(sql)
            if self.cursor.with_rows:
                return self.cursor.fetchall()
            return []
        except Exception as e:
            messagebox.showerror("Query Error", str(e))
            return None

    # ---------- JOIN query functions ----------
    def q_books_with_authors(self):
        sql = """
        SELECT b.book_id, b.title, b.isbn, GROUP_CONCAT(a.author_name SEPARATOR ', ') AS authors
        FROM books b
        LEFT JOIN book_authors ba ON b.book_id = ba.book_id
        LEFT JOIN authors a ON ba.author_id = a.author_id
        GROUP BY b.book_id, b.title, b.isbn
        ORDER BY b.book_id;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_books_with_categories_tags(self):
        sql = """
        SELECT b.book_id, b.title, COALESCE(c.category_name,'Unknown') AS category,
               GROUP_CONCAT(DISTINCT t.tag_name ORDER BY t.tag_name SEPARATOR ', ') AS tags
        FROM books b
        LEFT JOIN categories c ON b.category_id = c.category_id
        LEFT JOIN book_tags bt ON b.book_id = bt.book_id
        LEFT JOIN tags t ON bt.tag_id = t.tag_id
        GROUP BY b.book_id, b.title, c.category_name
        ORDER BY b.book_id;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_borrows_with_details(self):
        sql = """
        SELECT br.borrow_id, br.borrow_date, br.due_date, br.return_date, br.status,
               b.title AS book_title,
               lender.full_name AS lender_name,
               borrower.full_name AS borrower_name
        FROM borrows br
        LEFT JOIN books b ON br.book_id = b.book_id
        LEFT JOIN members lender ON br.lender_id = lender.member_id
        LEFT JOIN members borrower ON br.borrower_id = borrower.member_id
        ORDER BY br.borrow_id DESC;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_club_members(self):
        sql = """
        SELECT cm.club_id, cl.club_name, cm.member_id, m.full_name, cm.role, cm.joined_at
        FROM club_memberships cm
        JOIN clubs cl ON cm.club_id = cl.club_id
        JOIN members m ON cm.member_id = m.member_id
        ORDER BY cm.club_id, cm.joined_at;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_reviews_with_members_books(self):
        sql = """
        SELECT rv.review_id, rv.review_date, rv.rating, rv.review_text,
               b.book_id, b.title AS book_title,
               m.member_id, m.full_name AS member_name
        FROM reviews rv
        JOIN books b ON rv.book_id = b.book_id
        JOIN members m ON rv.member_id = m.member_id
        ORDER BY rv.review_date DESC;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_wishlist_books_members(self):
        sql = """
        SELECT w.wishlist_id, m.member_id, m.full_name,
               GROUP_CONCAT(b.title ORDER BY b.title SEPARATOR ', ') AS wishlist_books
        FROM wishlists w
        JOIN members m ON w.member_id = m.member_id
        LEFT JOIN wishlist_books wb ON w.wishlist_id = wb.wishlist_id
        LEFT JOIN books b ON wb.book_id = b.book_id
        GROUP BY w.wishlist_id, m.member_id, m.full_name;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    # ---------- AGGREGATE query functions ----------
    def q_top_borrowed_books(self):
        sql = """
        SELECT b.book_id, b.title, COUNT(br.borrow_id) AS borrow_count,
               ROUND(AVG(rv.rating),2) AS avg_rating
        FROM books b
        LEFT JOIN borrows br ON b.book_id = br.book_id
        LEFT JOIN reviews rv ON b.book_id = rv.book_id
        GROUP BY b.book_id, b.title
        ORDER BY borrow_count DESC, avg_rating DESC
        LIMIT 5;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_monthly_transactions(self):
        sql = """
        SELECT DATE_FORMAT(transaction_date, '%Y-%m') AS month,
               COUNT(*) AS total_transactions,
               ROUND(SUM(amount),2) AS total_amount_collected
        FROM transactions
        WHERE status = 'completed'
        GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
        ORDER BY month DESC;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_avg_rating_per_book(self):
        sql = """
        SELECT b.book_id, b.title, ROUND(AVG(rv.rating),2) AS avg_rating, COUNT(rv.review_id) AS rating_count
        FROM books b
        LEFT JOIN reviews rv ON b.book_id = rv.book_id
        GROUP BY b.book_id, b.title
        ORDER BY avg_rating DESC;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_borrow_count_per_member(self):
        sql = """
        SELECT m.member_id, m.full_name, COUNT(br.borrow_id) AS borrow_count
        FROM members m
        LEFT JOIN borrows br ON m.member_id = br.borrower_id
        GROUP BY m.member_id, m.full_name
        ORDER BY borrow_count DESC;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_books_borrowed_per_category(self):
        sql = """
        SELECT c.category_id, c.category_name, COUNT(br.borrow_id) AS borrowed_count
        FROM categories c
        LEFT JOIN books b ON c.category_id = b.category_id
        LEFT JOIN borrows br ON b.book_id = br.book_id
        GROUP BY c.category_id, c.category_name
        ORDER BY borrowed_count DESC;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_total_members_per_club(self):
        sql = """
        SELECT cl.club_id, cl.club_name, COUNT(cm.member_id) AS member_count
        FROM clubs cl
        LEFT JOIN club_memberships cm ON cl.club_id = cm.club_id
        GROUP BY cl.club_id, cl.club_name
        ORDER BY member_count DESC;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    # ---------- NESTED / Subquery functions ----------
    def q_books_rating_above_avg(self):
        sql = """
        SELECT b.book_id, b.title, ROUND(AVG(rv.rating),2) AS avg_rating
        FROM books b
        JOIN reviews rv ON b.book_id = rv.book_id
        GROUP BY b.book_id, b.title
        HAVING AVG(rv.rating) > (SELECT AVG(rating) FROM reviews);
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_members_borrowed_more_than_avg(self):
        sql = """
        SELECT m.member_id, m.full_name, COUNT(br.borrow_id) AS borrow_count
        FROM members m
        LEFT JOIN borrows br ON m.member_id = br.borrower_id
        GROUP BY m.member_id, m.full_name
        HAVING COUNT(br.borrow_id) > (SELECT AVG(bc) FROM (
            SELECT COUNT(*) AS bc FROM borrows GROUP BY borrower_id
        ) t);
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_books_never_borrowed(self):
        sql = """
        SELECT b.book_id, b.title
        FROM books b
        LEFT JOIN borrows br ON b.book_id = br.book_id
        WHERE br.borrow_id IS NULL;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_members_never_borrowed(self):
        sql = """
        SELECT m.member_id, m.full_name
        FROM members m
        LEFT JOIN borrows br ON m.member_id = br.borrower_id
        WHERE br.borrow_id IS NULL;
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_books_borrowed_by_member(self):
        # prompt user for member id
        member_id = simpledialog.askinteger("Member ID", "Enter member_id to list books borrowed by:")
        if member_id is None:
            return
        sql = """
        SELECT br.borrow_id, br.borrow_date, br.due_date, b.book_id, b.title
        FROM borrows br
        JOIN books b ON br.book_id = b.book_id
        WHERE br.borrower_id = %s
        ORDER BY br.borrow_date DESC;
        """
        rows = self.safe_execute_fetch(sql, (member_id,))
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    def q_books_above_avg_late_fines(self):
        # assumes transactions amount for late_fine per borrow present
        sql = """
        SELECT b.book_id, b.title, SUM(t.amount) AS total_fines
        FROM transactions t
        JOIN borrows br ON t.borrow_id = br.borrow_id
        JOIN books b ON br.book_id = b.book_id
        WHERE t.transaction_type = 'late_fine'
        GROUP BY b.book_id, b.title
        HAVING SUM(t.amount) > (SELECT AVG(total_fines) FROM (
            SELECT SUM(t2.amount) AS total_fines
            FROM transactions t2
            JOIN borrows br2 ON t2.borrow_id = br2.borrow_id
            JOIN books b2 ON br2.book_id = b2.book_id
            WHERE t2.transaction_type = 'late_fine'
            GROUP BY b2.book_id
        ) x);
        """
        rows = self.safe_execute_fetch(sql)
        if rows is not None:
            self.display_rows_in_tree(rows, self.template_result_tree)

    # ---------- Users & Privileges Tab ----------
    def make_user_tab(self):
        ttk.Label(self.tab_users, text="MySQL User Management", font=("Arial", 14, "bold")).pack(pady=8)

        container = Frame(self.tab_users, bg="#111111")
        container.pack(fill=X, padx=10)

        # Admin box
        admin_frame = ttk.LabelFrame(container, text="Admin User (Full privileges)")
        admin_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=8, pady=8)

        ttk.Label(admin_frame, text="Username:").grid(row=0, column=0, padx=6, pady=6, sticky=W)
        self.admin_user = ttk.Entry(admin_frame, width=20)
        self.admin_user.grid(row=0, column=1, padx=6, pady=6)
        ttk.Label(admin_frame, text="Password:").grid(row=0, column=2, padx=6, pady=6, sticky=W)
        self.admin_pass = ttk.Entry(admin_frame, width=20, show="*")
        self.admin_pass.grid(row=0, column=3, padx=6, pady=6)

        ttk.Button(admin_frame, text="Create Admin", command=self.create_admin_user).grid(row=1, column=0, padx=6, pady=8)
        ttk.Button(admin_frame, text="Drop Admin", command=self.drop_admin_user).grid(row=1, column=1, padx=6, pady=8)
        ttk.Button(admin_frame, text="Grant ALL Privileges", command=self.grant_admin_privs).grid(row=1, column=2, padx=6, pady=8)
        ttk.Button(admin_frame, text="Revoke ALL Privileges", command=self.revoke_admin_privs).grid(row=1, column=3, padx=6, pady=8)

        # Normal user box
        normal_frame = ttk.LabelFrame(container, text="Normal User (select privileges)")
        normal_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=8, pady=8)

        ttk.Label(normal_frame, text="Username:").grid(row=0, column=0, padx=6, pady=6, sticky=W)
        self.norm_user = ttk.Entry(normal_frame, width=20)
        self.norm_user.grid(row=0, column=1, padx=6, pady=6)
        ttk.Label(normal_frame, text="Password:").grid(row=0, column=2, padx=6, pady=6, sticky=W)
        self.norm_pass = ttk.Entry(normal_frame, width=20, show="*")
        self.norm_pass.grid(row=0, column=3, padx=6, pady=6)

        self.priv_vars = {
            "SELECT": IntVar(value=1),
            "INSERT": IntVar(value=1),
            "UPDATE": IntVar(value=1),
            "DELETE": IntVar(value=0),
        }
        col = 0
        for k, v in self.priv_vars.items():
            cb = ttk.Checkbutton(normal_frame, text=k, variable=v)
            cb.grid(row=1, column=col, padx=6, pady=6)
            col += 1

        ttk.Button(normal_frame, text="Create User", command=self.create_normal_user).grid(row=2, column=0, padx=6, pady=8)
        ttk.Button(normal_frame, text="Drop User", command=self.drop_normal_user).grid(row=2, column=1, padx=6, pady=8)
        ttk.Button(normal_frame, text="Grant Selected Privs", command=self.grant_normal_privs).grid(row=2, column=2, padx=6, pady=8)
        ttk.Button(normal_frame, text="Revoke Selected Privs", command=self.revoke_normal_privs).grid(row=2, column=3, padx=6, pady=8)

        # Lower area: users list and control
        lower = Frame(self.tab_users, bg="#111111")
        lower.pack(fill=BOTH, expand=True, padx=10, pady=8)

        left = Frame(lower, bg="#111111")
        left.pack(side=LEFT, fill=BOTH, expand=True)

        ttk.Button(left, text="Show MySQL Users", command=self.show_users).pack(anchor=W, pady=4)
        ttk.Button(left, text="Refresh", command=self.show_users).pack(anchor=W, pady=4)
        self.user_tree = ttk.Treeview(left)
        self.user_tree.pack(fill=BOTH, expand=True, pady=6)

        right = Frame(lower, bg="#111111")
        right.pack(side=LEFT, fill=BOTH, expand=True, padx=12)
        ttk.Label(right, text="Selected user operations:").pack(anchor=W, pady=4)
        ttk.Button(right, text="Revoke All Privs (selected)", command=self.revoke_all_selected).pack(anchor=W, pady=6)
        ttk.Button(right, text="Grant DB All to selected", command=self.grant_db_all_selected).pack(anchor=W, pady=6)

    # Users methods
    def create_admin_user(self):
        u = self.admin_user.get().strip()
        p = self.admin_pass.get()
        if not u or not p:
            return messagebox.showwarning("Input required", "Enter username and password.")
        try:
            # Note: the parameter style will be substituted and quoted safely by connector
            self.cursor.execute("CREATE USER %s@'localhost' IDENTIFIED BY %s", (u, p))
            self.cursor.execute("GRANT ALL PRIVILEGES ON *.* TO %s@'localhost' WITH GRANT OPTION", (u,))
            self.cursor.execute("FLUSH PRIVILEGES")
            self.conn.commit()
            messagebox.showinfo("Success", f"Admin user '{u}' created and granted ALL privileges.")
            self.show_users()
        except Exception as e:
            messagebox.showerror("Create Admin Error", str(e))

    def drop_admin_user(self):
        u = self.admin_user.get().strip()
        if not u:
            return messagebox.showwarning("Input required", "Enter admin username to drop.")
        try:
            self.cursor.execute("DROP USER %s@'localhost'", (u,))
            self.conn.commit()
            messagebox.showinfo("Success", f"Admin user '{u}' dropped.")
            self.show_users()
        except Exception as e:
            messagebox.showerror("Drop Admin Error", str(e))

    def grant_admin_privs(self):
        u = self.admin_user.get().strip()
        if not u:
            return messagebox.showwarning("Input required", "Enter admin username.")
        try:
            self.cursor.execute("GRANT ALL PRIVILEGES ON *.* TO %s@'localhost' WITH GRANT OPTION", (u,))
            self.cursor.execute("FLUSH PRIVILEGES")
            self.conn.commit()
            messagebox.showinfo("Success", f"Granted ALL privileges to '{u}'.")
        except Exception as e:
            messagebox.showerror("Grant Error", str(e))

    def revoke_admin_privs(self):
        u = self.admin_user.get().strip()
        if not u:
            return messagebox.showwarning("Input required", "Enter admin username.")
        try:
            self.cursor.execute("REVOKE ALL PRIVILEGES, GRANT OPTION FROM %s@'localhost'", (u,))
            self.cursor.execute("FLUSH PRIVILEGES")
            self.conn.commit()
            messagebox.showinfo("Success", f"Revoked ALL privileges for '{u}'.")
        except Exception as e:
            messagebox.showerror("Revoke Error", str(e))

    def create_normal_user(self):
        u = self.norm_user.get().strip()
        p = self.norm_pass.get()
        if not u or not p:
            return messagebox.showwarning("Input required", "Enter username and password.")
        try:
            self.cursor.execute("CREATE USER %s@'localhost' IDENTIFIED BY %s", (u, p))
            self.conn.commit()
            messagebox.showinfo("Success", f"User '{u}' created.")
            self.show_users()
        except Exception as e:
            messagebox.showerror("Create User Error", str(e))

    def drop_normal_user(self):
        u = self.norm_user.get().strip()
        if not u:
            return messagebox.showwarning("Input required", "Enter username to drop.")
        try:
            self.cursor.execute("DROP USER %s@'localhost'", (u,))
            self.conn.commit()
            messagebox.showinfo("Success", f"User '{u}' dropped.")
            self.show_users()
        except Exception as e:
            messagebox.showerror("Drop User Error", str(e))

    def grant_normal_privs(self):
        u = self.norm_user.get().strip()
        if not u:
            return messagebox.showwarning("Input required", "Enter username.")
        privs = [k for k, v in self.priv_vars.items() if v.get() == 1]
        if not privs:
            return messagebox.showwarning("Select privileges", "Choose at least one privilege.")
        priv_str = ", ".join(privs)
        db = self.dbname.get()
        try:
            sql = f"GRANT {priv_str} ON `{db}`.* TO %s@'localhost'"
            self.cursor.execute(sql, (u,))
            self.cursor.execute("FLUSH PRIVILEGES")
            self.conn.commit()
            messagebox.showinfo("Success", f"Granted {priv_str} on {db}.* to '{u}'.")
        except Exception as e:
            messagebox.showerror("Grant Error", str(e))

    def revoke_normal_privs(self):
        u = self.norm_user.get().strip()
        if not u:
            return messagebox.showwarning("Input required", "Enter username.")
        privs = [k for k, v in self.priv_vars.items() if v.get() == 1]
        if not privs:
            return messagebox.showwarning("Select privileges", "Choose at least one privilege.")
        priv_str = ", ".join(privs)
        db = self.dbname.get()
        try:
            sql = f"REVOKE {priv_str} ON `{db}`.* FROM %s@'localhost'"
            self.cursor.execute(sql, (u,))
            self.cursor.execute("FLUSH PRIVILEGES")
            self.conn.commit()
            messagebox.showinfo("Success", f"Revoked {priv_str} on {db}.* from '{u}'.")
        except Exception as e:
            messagebox.showerror("Revoke Error", str(e))

    def show_users(self):
        try:
            self.cursor.execute("SELECT User AS user, Host AS host FROM mysql.user ORDER BY user")
            rows = self.cursor.fetchall()
            self.user_tree["columns"] = ["User", "Host"]
            self.user_tree["show"] = "headings"
            self.user_tree.heading("User", text="User")
            self.user_tree.heading("Host", text="Host")
            self.user_tree.delete(*self.user_tree.get_children())
            for r in rows:
                self.user_tree.insert("", END, values=[r["user"], r["host"]])
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def revoke_all_selected(self):
        sel = self.user_tree.selection()
        if not sel:
            return messagebox.showwarning("Select user", "Select a user row from the list.")
        for s in sel:
            user = self.user_tree.item(s)["values"][0]
            try:
                self.cursor.execute("REVOKE ALL PRIVILEGES, GRANT OPTION FROM %s@'localhost'", (user,))
                self.cursor.execute("FLUSH PRIVILEGES")
                self.conn.commit()
            except Exception as e:
                messagebox.showerror("Error revoking", f"{user}: {str(e)}")
                return
        messagebox.showinfo("Success", "Revoked privileges for selected user(s).")

    def grant_db_all_selected(self):
        sel = self.user_tree.selection()
        if not sel:
            return messagebox.showwarning("Select user", "Select a user row from the list.")
        db = self.dbname.get()
        for s in sel:
            user = self.user_tree.item(s)["values"][0]
            try:
                self.cursor.execute(f"GRANT ALL PRIVILEGES ON `{db}`.* TO %s@'localhost'", (user,))
                self.cursor.execute("FLUSH PRIVILEGES")
                self.conn.commit()
            except Exception as e:
                messagebox.showerror("Error granting", f"{user}: {str(e)}")
                return
        messagebox.showinfo("Success", f"Granted ALL on {db}.* to selected user(s).")

    # ---------- Functions / Procedures / Triggers tab ----------
    def make_fpt_tab(self):
        ttk.Label(self.tab_fpt, text="Functions / Procedures / Trigger Tests", font=("Arial", 14, "bold")).pack(pady=8)
        top = Frame(self.tab_fpt, bg="#111111")
        top.pack(padx=8, pady=6)

        # Buttons for known functions/procedures from your schema
        btn_frame = Frame(self.tab_fpt, bg="#111111")
        btn_frame.pack(fill=X, padx=8)

        ttk.Button(btn_frame, text="fn_avg_rating(book_id) → run", command=self.run_fn_avg_rating).pack(side=LEFT, padx=6, pady=6)
        ttk.Button(btn_frame, text="fn_due_status(borrow_id) → run", command=self.run_fn_due_status).pack(side=LEFT, padx=6, pady=6)
        ttk.Button(btn_frame, text="fn_late_fine(days) → run", command=self.run_fn_late_fine).pack(side=LEFT, padx=6, pady=6)

        ttk.Button(btn_frame, text="sp_borrow_book(book,lender,borrower,due)", command=self.run_sp_borrow_book).pack(side=LEFT, padx=6, pady=6)
        ttk.Button(btn_frame, text="sp_return_book(borrow_id)", command=self.run_sp_return_book).pack(side=LEFT, padx=6, pady=6)

        # trigger tests area
        trig_frame = ttk.LabelFrame(self.tab_fpt, text="Trigger Tests")
        trig_frame.pack(fill=X, padx=8, pady=8)
        ttk.Button(trig_frame, text="Test Insert on reviews", command=lambda: self.test_trigger("Test Insert on reviews")).pack(side=LEFT, padx=6, pady=6)
        ttk.Button(trig_frame, text="Test duplicate club_membership", command=lambda: self.test_trigger("Test duplicate club_membership")).pack(side=LEFT, padx=6, pady=6)
        ttk.Button(trig_frame, text="Test overdue update on borrows", command=lambda: self.test_trigger("Test overdue update on borrows")).pack(side=LEFT, padx=6, pady=6)

        # results
        self.fpt_tree = ttk.Treeview(self.tab_fpt)
        self.fpt_tree.pack(fill=BOTH, expand=True, padx=10, pady=10)

    # functions/procedure call helpers
    def run_fn_avg_rating(self):
        bid = simpledialog.askinteger("book_id", "Enter book_id for fn_avg_rating:")
        if bid is None: return
        q = "SELECT fn_avg_rating(%s) AS avg_rating"
        rows = self.safe_execute_fetch(q, (bid,))
        if rows is not None:
            self.display_rows_in_tree(rows, self.fpt_tree)

    def run_fn_due_status(self):
        bid = simpledialog.askinteger("borrow_id", "Enter borrow_id for fn_due_status:")
        if bid is None: return
        q = "SELECT fn_due_status(%s) AS due_status"
        rows = self.safe_execute_fetch(q, (bid,))
        if rows is not None:
            self.display_rows_in_tree(rows, self.fpt_tree)

    def run_fn_late_fine(self):
        days = simpledialog.askinteger("days", "Enter number of overdue days for fn_late_fine:")
        if days is None: return
        q = "SELECT fn_late_fine(%s) AS fine_amount"
        rows = self.safe_execute_fetch(q, (days,))
        if rows is not None:
            self.display_rows_in_tree(rows, self.fpt_tree)

    def run_sp_borrow_book(self):
        # ask for 4 parameters
        book_id = simpledialog.askinteger("book_id", "Enter book_id:")
        if book_id is None: return
        lender_id = simpledialog.askinteger("lender_id", "Enter lender_id:")
        if lender_id is None: return
        borrower_id = simpledialog.askinteger("borrower_id", "Enter borrower_id:")
        if borrower_id is None: return
        due_str = simpledialog.askstring("due_date", "Enter due_date (YYYY-MM-DD):")
        if due_str is None: return
        try:
            # callproc + fetch stored results if any
            self.cursor.callproc("sp_borrow_book", (book_id, lender_id, borrower_id, due_str))
            # commit in case the procedure made changes
            self.conn.commit()

            # after call, try fetching the most recent borrow for confirmation
            rows = self.safe_execute_fetch("SELECT * FROM borrows ORDER BY borrow_id DESC LIMIT 1")
            if rows is not None and rows:
                self.display_rows_in_tree(rows, self.fpt_tree)
            messagebox.showinfo("Success", "sp_borrow_book called.")
        except Exception as e:
            messagebox.showerror("Procedure Error", str(e))

    def run_sp_return_book(self):
        bid = simpledialog.askinteger("borrow_id", "Enter borrow_id to return:")
        if bid is None: return
        try:
            self.cursor.callproc("sp_return_book", (bid,))
            self.conn.commit()
            # show the updated borrow row
            rows = self.safe_execute_fetch("SELECT * FROM borrows WHERE borrow_id = %s", (bid,))
            if rows is not None and rows:
                self.display_rows_in_tree(rows, self.fpt_tree)
            # show most recent transaction if any (late fines)
            rows_txn = self.safe_execute_fetch("SELECT * FROM transactions ORDER BY transaction_id DESC LIMIT 1")
            if rows_txn is not None and rows_txn:
                # show transactions in a separate table below (we'll reuse fpt_tree but prefix)
                # combine both results by showing borrow first and then transaction (as separate calls)
                # we'll display transaction afterwards in same widget
                self.display_rows_in_tree(rows_txn, self.fpt_tree)
            messagebox.showinfo("Success", "sp_return_book called.")
        except Exception as e:
            messagebox.showerror("Procedure Error", str(e))

    def test_trigger(self, name):
        # Robust trigger tests that avoid unique-constraint conflicts and produce readable outputs.
        if not self.cursor:
            return messagebox.showwarning("Not connected", "Connect to the DB first.")
        try:
            if name == "Test Insert on reviews":
                # Choose a random book
                self.cursor.execute("SELECT book_id FROM books ORDER BY RAND() LIMIT 1")
                book_row = self.cursor.fetchone()
                if not book_row:
                    return messagebox.showerror("Error", "No book found in books table.")
                book_id = book_row["book_id"]

                # Find a member who hasn't reviewed this book yet
                self.cursor.execute(
                    "SELECT member_id FROM members "
                    "WHERE member_id NOT IN (SELECT member_id FROM reviews WHERE book_id=%s) "
                    "ORDER BY RAND() LIMIT 1",
                    (book_id,)
                )
                member_row = self.cursor.fetchone()
                if member_row:
                    member_id = member_row["member_id"]
                    review_text = "Trigger test"
                else:
                    # All members have reviewed this book — pick a random member but make review unique using timestamp
                    self.cursor.execute("SELECT member_id FROM members ORDER BY RAND() LIMIT 1")
                    member_row = self.cursor.fetchone()
                    if not member_row:
                        return messagebox.showerror("Error", "No members found.")
                    member_id = member_row["member_id"]
                    review_text = f"Trigger test {int(time.time())}"

                # Insert the review (rating 5)
                self.cursor.execute(
                    "INSERT INTO reviews (book_id, member_id, rating, review_text) VALUES (%s, %s, %s, %s)",
                    (book_id, member_id, 5, review_text)
                )
                self.conn.commit()

                # Optionally fetch/display the inserted review
                self.cursor.execute("SELECT * FROM reviews WHERE book_id=%s AND member_id=%s ORDER BY review_id DESC LIMIT 1", (book_id, member_id))
                inserted = self.cursor.fetchone()
                self.display_rows_in_tree([inserted] if inserted else [], self.fpt_tree)
                messagebox.showinfo("Trigger Test", f"Inserted review (book={book_id}, member={member_id}). trg_update_avg_rating should have fired (check triggers).")

            elif name == "Test duplicate club_membership":
                # Attempt to insert a duplicate membership (it should be blocked by trigger/constraint)
                # Pick an existing membership and try to insert same
                self.cursor.execute("SELECT club_id, member_id FROM club_memberships LIMIT 1")
                row = self.cursor.fetchone()
                if not row:
                    return messagebox.showerror("Error", "No existing club_memberships to duplicate.")
                club_id = row["club_id"]
                member_id = row["member_id"]
                try:
                    self.cursor.execute("INSERT INTO club_memberships (club_id, member_id, role) VALUES (%s, %s, %s)", (club_id, member_id, "member"))
                    self.conn.commit()
                    # If the DB allowed, show inserted row (unexpected)
                    self.cursor.execute("SELECT * FROM club_memberships WHERE club_id=%s AND member_id=%s", (club_id, member_id))
                    rows = self.cursor.fetchall()
                    self.display_rows_in_tree(rows, self.fpt_tree)
                    messagebox.showinfo("Trigger Test", "Duplicate insertion succeeded (no trigger prevented it).")
                except Exception as e:
                    # expected: duplicate error or trigger SIGNAL
                    messagebox.showinfo("Trigger Test — Expected Failure", f"Insert blocked: {str(e)}")
                    # Show original membership
                    self.cursor.execute("SELECT * FROM club_memberships WHERE club_id=%s AND member_id=%s", (club_id, member_id))
                    rows = self.cursor.fetchall()
                    if rows:
                        self.display_rows_in_tree(rows, self.fpt_tree)

            elif name == "Test overdue update on borrows":
                # Update some borrow to overdue to fire trg_auto_late_fine
                # Choose a borrow that is not overdue yet
                self.cursor.execute("SELECT borrow_id FROM borrows WHERE status <> 'overdue' LIMIT 1")
                row = self.cursor.fetchone()
                if not row:
                    return messagebox.showerror("Error", "No eligible borrows to update.")
                borrow_id = row["borrow_id"]
                # Update status -> this should fire trigger and insert transaction (pending)
                self.cursor.execute("UPDATE borrows SET status='overdue' WHERE borrow_id=%s", (borrow_id,))
                self.conn.commit()
                # show borrow row
                br = self.safe_execute_fetch("SELECT * FROM borrows WHERE borrow_id=%s", (borrow_id,))
                # show last inserted transaction (if any)
                tx = self.safe_execute_fetch("SELECT * FROM transactions ORDER BY transaction_id DESC LIMIT 1")
                if br:
                    self.display_rows_in_tree(br, self.fpt_tree)
                if tx:
                    messagebox.showinfo("Trigger Test", f"Updated borrow to overdue (borrow_id={borrow_id}). Check the latest transaction for pending fine.")
                    self.display_rows_in_tree(tx, self.fpt_tree)
                else:
                    messagebox.showinfo("Trigger Test", "Updated borrow to overdue. No transaction found (trigger may not have inserted one).")
            else:
                messagebox.showwarning("Unknown test", f"Unknown trigger test: {name}")
        except Exception as e:
            messagebox.showerror("Trigger Test Error", str(e))

# -------------------------
# Run App
# -------------------------
if __name__ == "__main__":
    app = DBApp()
    app.mainloop()