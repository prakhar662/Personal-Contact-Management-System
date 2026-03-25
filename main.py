import customtkinter as ctk
from dsa.trie import Trie
from dsa.bst import ContactBST
from dsa.stack import Stack

# ---------------- COUNTRY CODES ----------------
COUNTRY_CODES = [
    "🇮🇳 +91 (India)",
    "🇺🇸 +1 (USA)",
    "🇬🇧 +44 (UK)",
    "🇦🇺 +61 (Australia)",
    "🇨🇦 +1 (Canada)",
    "🇩🇪 +49 (Germany)",
    "🇫🇷 +33 (France)",
    "🇯🇵 +81 (Japan)",
    "🇨🇳 +86 (China)",
    "🇧🇷 +55 (Brazil)",
    "🇿🇦 +27 (South Africa)",
    "🇦🇪 +971 (UAE)",
    "🇸🇬 +65 (Singapore)",
    "🇳🇿 +64 (New Zealand)",
    "🇷🇺 +7 (Russia)",
    "🇰🇷 +82 (South Korea)"
]

# ---------------- BACKEND ----------------
class ContactManager:
    def __init__(self):
        self.contacts = {}
        self.trie = Trie()
        self.bst = ContactBST()
        self.undo_stack = Stack()
        self.theme = "dark"

    def add_contact(self, name, phone, email):
        if not name or name in self.contacts:
            return "Contact already exists or name empty"

        self.contacts[name] = {
            "phone": phone,
            "email": email
        }
        self.trie.insert(name)
        return "Contact added successfully"

    def get_sorted_contacts(self):
        self.bst = ContactBST()
        for name, contact in self.contacts.items():
            self.bst.insert(name, contact)
        return self.bst.inorder()

    def search_contacts(self, prefix):
        names = self.trie.search_prefix(prefix)
        return {name: self.contacts[name] for name in names}

    def delete_contact(self, name):
        if name not in self.contacts:
            return "Contact not found"

        self.undo_stack.push((name, self.contacts[name]))
        del self.contacts[name]
        return "Contact deleted"

    def undo_delete(self):
        last = self.undo_stack.pop()
        if not last:
            return "Nothing to undo"

        name, contact = last
        self.contacts[name] = contact
        self.trie.insert(name)
        return "Delete undone"

    def update_contact(self, name, new_phone, new_email):
        if name not in self.contacts:
            return "Contact not found"

        self.contacts[name]["phone"] = new_phone
        self.contacts[name]["email"] = new_email
        return "Contact updated successfully"

    def export_to_file(self, filename="contacts.csv"):
        with open(filename, "w") as f:
            f.write("Name,Phone,Email\n")
            for name, data in self.contacts.items():
                f.write(f"{name},{data['phone']},{data['email']}\n")
        return "Contacts exported successfully"

    def toggle_theme(self):
        if self.theme == "dark":
            ctk.set_appearance_mode("light")
            self.theme = "light"
        else:
            ctk.set_appearance_mode("dark")
            self.theme = "dark"


cm = ContactManager()

# ---------------- UI SETUP ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Contact Management System")
app.geometry("900x600")
app.resizable(False, False)

# ---------------- ADD CONTACT ----------------
def open_add_contact_form():
    form = ctk.CTkToplevel(app)
    form.title("Add Contact")
    form.geometry("400x380")
    form.resizable(False, False)

    ctk.CTkLabel(form, text="Add New Contact", font=("Arial", 20, "bold")).pack(pady=20)

    name = ctk.CTkEntry(form, placeholder_text="Name")
    name.pack(pady=6)

    phone_frame = ctk.CTkFrame(form, fg_color="transparent")
    phone_frame.pack(pady=6)

    country_code = ctk.CTkOptionMenu(phone_frame, values=COUNTRY_CODES, width=200)
    country_code.set("🇮🇳 +91 (India)")
    country_code.pack(side="left", padx=5)

    phone = ctk.CTkEntry(phone_frame, placeholder_text="Phone Number", width=200)
    phone.pack(side="left", padx=5)

    email = ctk.CTkEntry(form, placeholder_text="Email")
    email.pack(pady=6)

    status = ctk.CTkLabel(form, text="")
    status.pack(pady=10)

    def save():
        code = country_code.get().split()[1]
        result = cm.add_contact(name.get(), f"{code} {phone.get()}", email.get())
        status.configure(text=result)
        if "successfully" in result.lower():
            form.destroy()

    ctk.CTkButton(form, text="Save Contact", command=save).pack(pady=12)

# ---------------- VIEW CONTACTS ----------------
def open_view_contacts():
    view = ctk.CTkToplevel(app)
    view.title("All Contacts")
    view.geometry("500x400")

    ctk.CTkLabel(view, text="All Contacts (Sorted)", font=("Arial", 20, "bold")).pack(pady=10)

    box = ctk.CTkTextbox(view, width=460, height=300)
    box.pack(pady=10)

    for name, data in cm.get_sorted_contacts():
        box.insert("end", f"{name} | {data['phone']} | {data['email']}\n")

    box.configure(state="disabled")

# ---------------- SEARCH CONTACT ----------------
def open_search_contact():
    win = ctk.CTkToplevel(app)
    win.title("Search Contact")
    win.geometry("500x400")

    ctk.CTkLabel(
        win,
        text="Search Contact (Prefix)",
        font=("Arial", 20, "bold")
    ).pack(pady=10)

    entry = ctk.CTkEntry(
        win,
        placeholder_text="Type name prefix"
    )
    entry.pack(pady=10)

    box = ctk.CTkTextbox(win, width=460, height=260)
    box.pack(pady=10)

    def search():
        prefix = entry.get()

        box.configure(state="normal")
        box.delete("1.0", "end")

        results = cm.search_contacts(prefix)

        if not results:
            box.insert("end", "No contacts found.")
        else:
            for name, data in results.items():
                box.insert(
                    "end",
                    f"{name} | {data['phone']} | {data['email']}\n"
                )

        box.configure(state="disabled")

    # 🔥 LIVE SEARCH (this is the key line)
    entry.bind("<KeyRelease>", lambda event: search())

# ---------------- DELETE CONTACT ----------------
def open_delete_contact():
    win = ctk.CTkToplevel(app)
    win.title("Delete Contact")
    win.geometry("350x250")

    ctk.CTkLabel(win, text="Delete Contact", font=("Arial", 20, "bold")).pack(pady=20)

    name = ctk.CTkEntry(win, placeholder_text="Enter name to delete")
    name.pack(pady=10)

    status = ctk.CTkLabel(win, text="")
    status.pack(pady=10)

    def delete():
        status.configure(text=cm.delete_contact(name.get()))

    ctk.CTkButton(win, text="Delete", command=delete).pack(pady=5)

def undo_delete():
    print(cm.undo_delete())

# ---------------- UPDATE CONTACT ----------------
def open_update_contact():
    win = ctk.CTkToplevel(app)
    win.title("Update Contact")
    win.geometry("400x320")

    ctk.CTkLabel(win, text="Update Contact", font=("Arial", 20, "bold")).pack(pady=15)

    name = ctk.CTkEntry(win, placeholder_text="Name (existing)")
    name.pack(pady=6)

    phone = ctk.CTkEntry(win, placeholder_text="New Phone")
    phone.pack(pady=6)

    email = ctk.CTkEntry(win, placeholder_text="New Email")
    email.pack(pady=6)

    status = ctk.CTkLabel(win, text="")
    status.pack(pady=10)

    def update():
        status.configure(text=cm.update_contact(name.get(), phone.get(), email.get()))

    ctk.CTkButton(win, text="Update", command=update).pack(pady=10)

# ---------------- EXPORT ----------------
def export_contacts():
    print(cm.export_to_file())

# ---------------- MAIN WINDOW ----------------
ctk.CTkLabel(app, text="Contact Management System", font=("Arial", 28, "bold")).pack(pady=30)

ctk.CTkButton(app, text="Add Contact", width=220, command=open_add_contact_form).pack(pady=8)
ctk.CTkButton(app, text="View All Contacts", width=220, command=open_view_contacts).pack(pady=8)
ctk.CTkButton(app, text="Search Contact", width=220, command=open_search_contact).pack(pady=8)
ctk.CTkButton(app, text="Delete Contact", width=220, command=open_delete_contact).pack(pady=8)
ctk.CTkButton(app, text="Undo Delete", width=220, command=undo_delete).pack(pady=8)
ctk.CTkButton(app, text="Update Contact", width=220, command=open_update_contact).pack(pady=8)
ctk.CTkButton(app, text="Export Contacts", width=220, command=export_contacts).pack(pady=8)
ctk.CTkButton(app, text="Toggle Dark / Light Mode", width=220, command=cm.toggle_theme).pack(pady=8)

app.mainloop()