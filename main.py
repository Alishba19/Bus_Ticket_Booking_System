
import tkinter as tk
from tkinter import messagebox
import json
import os
import uuid

# =====================================
# BUS TICKET BOOKING SYSTEM
# =====================================

TOTAL_SEATS = 20
TICKET_PRICE = 1500
FILE_NAME = "bookings.json"

BG = "#F3F6F8"
GREEN = "#80CC00"
DARK_GREEN = "#347A19"
WHITE = "#FFFFFF"
GRAY = "#E5E7EB"
RED = "#DC4444"

bookings = []
selected_seats = []
seat_buttons = {}
gender_var = None


# =====================================
# LOAD BOOKINGS
# =====================================

def load_bookings():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as file:
                data = json.load(file)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            messagebox.showerror("File Error", "Could not read booking file.")
            return []
    return []


# =====================================
# SAVE BOOKINGS
# =====================================

def save_bookings():
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(bookings, file, indent=4)
        return True
    except OSError:
        messagebox.showerror("Save Error", "Could not save booking information.")
        return False


# =====================================
# GET RESERVED SEATS
# =====================================

def get_reserved_seats():
    reserved = []
    for booking in bookings:
        for seat in booking.get("seats", []):
            if isinstance(seat, int) and 1 <= seat <= TOTAL_SEATS:
                reserved.append(seat)
    return reserved


# =====================================
# UPDATE SEATS
# =====================================

def update_seats():
    reserved = get_reserved_seats()

    for seat in range(1, TOTAL_SEATS + 1):
        button = seat_buttons[seat]

        if seat in reserved:
            button.config(
                text=f"{seat}\nBooked",
                bg=GRAY,
                fg="#777777",
                state="disabled",
                relief="flat"
            )
        elif seat in selected_seats:
            button.config(
                text=f"{seat}\nSelected",
                bg=GREEN,
                fg="#173500",
                state="normal",
                relief="sunken"
            )
        else:
            button.config(
                text=f"{seat}\nAvailable",
                bg=WHITE,
                fg=DARK_GREEN,
                state="normal",
                relief="solid"
            )

    update_total()


# =====================================
# SELECT / DESELECT SEATS
# =====================================

def toggle_seat(seat):
    reserved = get_reserved_seats()

    if seat in reserved:
        return

    if seat in selected_seats:
        selected_seats.remove(seat)
    else:
        selected_seats.append(seat)

    selected_seats.sort()
    update_seats()


# =====================================
# CALCULATE TOTAL
# =====================================

def update_total():
    total = len(selected_seats) * TICKET_PRICE

    if selected_seats:
        selected_label.config(
            text=", ".join(map(str, selected_seats))
        )
    else:
        selected_label.config(text="No seats selected")

    total_label.config(text=f"Rs. {total:,}")


# =====================================
# VIEW AVAILABLE SEATS
# =====================================

def view_available_seats():
    reserved = set(get_reserved_seats())
    available = TOTAL_SEATS - len(reserved)

    messagebox.showinfo(
        "Available Seats",
        f"Total Seats: {TOTAL_SEATS}\n"
        f"Available Seats: {available}\n"
        f"Reserved Seats: {len(reserved)}"
    )

    update_seats()


# =====================================
# DISPLAY DIGITAL TICKET
# =====================================

def display_ticket(ticket):
    ticket_text.config(state="normal")
    ticket_text.delete("1.0", tk.END)
    ticket_text.insert(tk.END, ticket)
    ticket_text.config(state="disabled")


# =====================================
# BOOK TICKET
# =====================================

def book_ticket():
    name = name_entry.get().strip()
    gender = gender_var.get()
    phone = phone_entry.get().strip()
    destination = destination_entry.get().strip()

    if not name or not phone or not destination:
        messagebox.showwarning(
            "Missing Information",
            "Please enter all passenger details."
        )
        return

    if gender not in ["Female", "Male"]:
        messagebox.showwarning(
            "Select Gender",
            "Please select Female or Male."
        )
        return

    if not phone.isdigit():
        messagebox.showwarning(
            "Invalid Phone",
            "Please enter phone number using digits only."
        )
        return

    if not selected_seats:
        messagebox.showwarning(
            "No Seats Selected",
            "Please select at least one seat."
        )
        return

    reserved = get_reserved_seats()

    for seat in selected_seats:
        if seat in reserved:
            messagebox.showerror(
                "Seat Reserved",
                f"Seat {seat} is already booked."
            )
            update_seats()
            return

    total = len(selected_seats) * TICKET_PRICE
    booking_id = "BUS-" + uuid.uuid4().hex[:10].upper()

    booking = {
        "booking_id": booking_id,
        "passenger_name": name,
        "gender": gender,
        "phone": phone,
        "destination": destination,
        "seats": selected_seats.copy(),
        "ticket_price": TICKET_PRICE,
        "total_price": total
    }

    bookings.append(booking)

    if not save_bookings():
        bookings.pop()
        return

    ticket = f"""
========================================
          BUS TICKET CONFIRMATION
========================================

Booking ID    : {booking_id}

Passenger     : {name}
Gender        : {gender}
Phone Number  : {phone}
Destination   : {destination}

Seat Numbers  : {", ".join(map(str, selected_seats))}
Total Seats   : {len(selected_seats)}

Price / Seat  : Rs. {TICKET_PRICE:,}

----------------------------------------
TOTAL PRICE   : Rs. {total:,}
========================================

          BOOKING SUCCESSFUL!

          THANK YOU FOR BOOKING!
========================================
"""

    display_ticket(ticket)

    messagebox.showinfo(
        "Booking Successful",
        "Your ticket has been booked successfully!"
    )

    name_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)
    destination_entry.delete(0, tk.END)

    gender_var.set("Female")
    selected_seats.clear()
    update_seats()


# =====================================
# EXIT APPLICATION
# =====================================

def exit_program():
    answer = messagebox.askyesno(
        "Exit",
        "Are you sure you want to exit?"
    )

    if answer:
        root.destroy()


# =====================================
# MAIN WINDOW
# =====================================

root = tk.Tk()
root.title("Bus Ticket Booking System")
root.geometry("1200x750")
root.minsize(900, 600)
root.resizable(True, True)

try:
    root.state("zoomed")
except tk.TclError:
    pass

root.configure(bg=BG)

gender_var = tk.StringVar(value="Female")


# =====================================
# MENU BAR
# =====================================

menu_bar = tk.Menu(root)
booking_menu = tk.Menu(menu_bar, tearoff=0)

booking_menu.add_command(label="Book Ticket", command=book_ticket)
booking_menu.add_command(
    label="View Available Seats",
    command=view_available_seats
)
booking_menu.add_separator()
booking_menu.add_command(label="Exit", command=exit_program)

menu_bar.add_cascade(label="Booking", menu=booking_menu)
root.config(menu=menu_bar)


# =====================================
# HEADER
# =====================================

header = tk.Frame(root, bg=GREEN, height=75)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="BUS BOOKING",
    font=("Arial", 25, "bold"),
    bg=GREEN,
    fg=WHITE
).pack(side="left", padx=30, pady=15)

tk.Label(
    header,
    text="ONLINE TICKET RESERVATION",
    font=("Arial", 12, "bold"),
    bg=GREEN,
    fg=WHITE
).pack(side="right", padx=30)


# =====================================
# MAIN CONTENT
# =====================================

main_frame = tk.Frame(root, bg=BG)

main_frame.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=12
)


# =====================================
# LEFT PANEL WITH SCROLLBAR
# =====================================

left_container = tk.Frame(main_frame, bg=BG)

left_container.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 10)
)

left_canvas = tk.Canvas(
    left_container,
    bg=WHITE,
    highlightthickness=0
)

left_scrollbar = tk.Scrollbar(
    left_container,
    orient="vertical",
    command=left_canvas.yview
)

left_canvas.configure(yscrollcommand=left_scrollbar.set)

left_scrollbar.pack(side="right", fill="y")
left_canvas.pack(side="left", fill="both", expand=True)

left_frame = tk.Frame(
    left_canvas,
    bg=WHITE,
    padx=20,
    pady=15
)

left_window = left_canvas.create_window(
    (0, 0),
    window=left_frame,
    anchor="nw"
)


def update_scroll_region(event=None):
    left_canvas.configure(
        scrollregion=left_canvas.bbox("all")
    )


def resize_left_content(event):
    left_canvas.itemconfigure(
        left_window,
        width=event.width
    )


left_frame.bind("<Configure>", update_scroll_region)
left_canvas.bind("<Configure>", resize_left_content)


def scroll_left_panel(event):
    left_canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


left_canvas.bind(
    "<Enter>",
    lambda event: left_canvas.bind_all(
        "<MouseWheel>", scroll_left_panel
    )
)

left_canvas.bind(
    "<Leave>",
    lambda event: left_canvas.unbind_all("<MouseWheel>")
)


# =====================================
# RIGHT PANEL WITH SCROLLBAR
# =====================================

right_container = tk.Frame(main_frame, bg=BG)

right_container.pack(
    side="right",
    fill="both",
    expand=True
)

right_canvas = tk.Canvas(
    right_container,
    bg=WHITE,
    highlightthickness=0
)

right_scrollbar = tk.Scrollbar(
    right_container,
    orient="vertical",
    command=right_canvas.yview
)

right_canvas.configure(yscrollcommand=right_scrollbar.set)

right_scrollbar.pack(side="right", fill="y")
right_canvas.pack(side="left", fill="both", expand=True)

right_frame = tk.Frame(
    right_canvas,
    bg=WHITE,
    padx=20,
    pady=15,
    highlightbackground=GRAY,
    highlightthickness=1
)

right_window = right_canvas.create_window(
    (0, 0),
    window=right_frame,
    anchor="nw"
)


def update_right_scroll(event=None):
    right_canvas.configure(
        scrollregion=right_canvas.bbox("all")
    )


def resize_right_content(event):
    right_canvas.itemconfigure(
        right_window,
        width=event.width
    )


right_frame.bind("<Configure>", update_right_scroll)
right_canvas.bind("<Configure>", resize_right_content)


def scroll_right_panel(event):
    right_canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


right_canvas.bind(
    "<Enter>",
    lambda event: right_canvas.bind_all(
        "<MouseWheel>", scroll_right_panel
    )
)

right_canvas.bind(
    "<Leave>",
    lambda event: right_canvas.unbind_all("<MouseWheel>")
)


# =====================================
# PASSENGER DETAILS
# =====================================

tk.Label(
    left_frame,
    text="1. Passenger Details",
    font=("Arial", 18, "bold"),
    bg=WHITE
).pack(anchor="w", pady=(0, 15))


tk.Label(
    left_frame,
    text="Gender *",
    font=("Arial", 11, "bold"),
    bg=WHITE
).pack(anchor="w", pady=(5, 3))


gender_frame = tk.Frame(left_frame, bg=WHITE)
gender_frame.pack(anchor="w", pady=5)

tk.Radiobutton(
    gender_frame,
    text="Female",
    variable=gender_var,
    value="Female",
    bg=WHITE,
    fg=DARK_GREEN,
    activebackground=WHITE,
    font=("Arial", 11),
    selectcolor="#E9F4D9"
).pack(side="left", padx=(0, 15))

tk.Radiobutton(
    gender_frame,
    text="Male",
    variable=gender_var,
    value="Male",
    bg=WHITE,
    fg=DARK_GREEN,
    activebackground=WHITE,
    font=("Arial", 11),
    selectcolor="#E9F4D9"
).pack(side="left")


# =====================================
# PASSENGER ENTRY FIELDS
# =====================================

def create_field(parent, label):
    tk.Label(
        parent,
        text=label,
        font=("Arial", 11, "bold"),
        bg=WHITE
    ).pack(anchor="w", pady=(5, 3))

    entry = tk.Entry(
        parent,
        font=("Arial", 12),
        relief="solid",
        bd=1
    )

    entry.pack(
        fill="x",
        ipady=7,
        pady=(0, 5)
    )

    return entry


name_entry = create_field(left_frame, "Passenger Name *")
phone_entry = create_field(left_frame, "Phone Number *")
destination_entry = create_field(left_frame, "Destination *")


# =====================================
# SEAT SELECTION
# =====================================

tk.Label(
    left_frame,
    text="2. Select Your Seats",
    font=("Arial", 18, "bold"),
    bg=WHITE
).pack(anchor="w", pady=(15, 10))


legend = tk.Frame(left_frame, bg=WHITE)
legend.pack(anchor="w", pady=5)

tk.Label(
    legend,
    text="■ Available",
    fg=DARK_GREEN,
    bg=WHITE
).pack(side="left", padx=5)

tk.Label(
    legend,
    text="■ Selected",
    fg="#65A500",
    bg=WHITE
).pack(side="left", padx=5)

tk.Label(
    legend,
    text="■ Reserved",
    fg="#888888",
    bg=WHITE
).pack(side="left", padx=5)


# =====================================
# CREATE 20 SEATS
# =====================================

seat_frame = tk.Frame(left_frame, bg=WHITE)
seat_frame.pack(pady=10)

for seat in range(1, TOTAL_SEATS + 1):

    button = tk.Button(
        seat_frame,
        text=f"{seat}\nAvailable",
        width=9,
        height=2,
        font=("Arial", 9, "bold"),
        bg=WHITE,
        fg=DARK_GREEN,
        relief="solid",
        bd=1,
        command=lambda s=seat: toggle_seat(s)
    )

    row = (seat - 1) // 4
    column = (seat - 1) % 4

    button.grid(
        row=row,
        column=column,
        padx=5,
        pady=5
    )

    seat_buttons[seat] = button


# =====================================
# BOOKING SUMMARY
# =====================================

tk.Label(
    right_frame,
    text="3. Your Booking",
    font=("Arial", 20, "bold"),
    bg=WHITE
).pack(anchor="w", pady=(0, 15))

tk.Label(
    right_frame,
    text="Selected Seats",
    font=("Arial", 11, "bold"),
    bg=WHITE
).pack(anchor="w")

selected_label = tk.Label(
    right_frame,
    text="No seats selected",
    font=("Arial", 11),
    bg=WHITE,
    fg=DARK_GREEN
)

selected_label.pack(anchor="w", pady=8)

tk.Label(
    right_frame,
    text="Ticket Price: Rs. 1,500 per seat",
    font=("Arial", 11),
    bg=WHITE
).pack(anchor="w", pady=10)

tk.Label(
    right_frame,
    text="Total Amount",
    font=("Arial", 12, "bold"),
    bg=WHITE
).pack(anchor="w")

total_label = tk.Label(
    right_frame,
    text="Rs. 0",
    font=("Arial", 25, "bold"),
    bg=WHITE,
    fg=DARK_GREEN
)

total_label.pack(anchor="w", pady=5)


# =====================================
# ACTION BUTTONS
# =====================================

tk.Button(
    right_frame,
    text="BOOK TICKET",
    font=("Arial", 12, "bold"),
    bg=GREEN,
    fg=WHITE,
    activebackground=DARK_GREEN,
    activeforeground=WHITE,
    relief="flat",
    command=book_ticket,
    cursor="hand2"
).pack(fill="x", ipady=10, pady=(12, 7))

tk.Button(
    right_frame,
    text="VIEW AVAILABLE SEATS",
    font=("Arial", 11, "bold"),
    bg="#E9F4D9",
    fg=DARK_GREEN,
    relief="flat",
    command=view_available_seats,
    cursor="hand2"
).pack(fill="x", ipady=9, pady=5)

tk.Button(
    right_frame,
    text="EXIT",
    font=("Arial", 11, "bold"),
    bg="#FCE8E8",
    fg=RED,
    relief="flat",
    command=exit_program,
    cursor="hand2"
).pack(fill="x", ipady=9, pady=5)


# =====================================
# DIGITAL TICKET
# =====================================

tk.Label(
    right_frame,
    text="4. Digital Ticket",
    font=("Arial", 17, "bold"),
    bg=WHITE
).pack(anchor="w", pady=(15, 8))

ticket_container = tk.Frame(right_frame, bg=WHITE)

ticket_container.pack(
    fill="both",
    expand=True
)

ticket_scrollbar = tk.Scrollbar(
    ticket_container,
    orient="vertical"
)

ticket_text = tk.Text(
    ticket_container,
    height=15,
    font=("Courier New", 10),
    bg="#F5F8F2",
    fg="#222222",
    relief="solid",
    bd=1,
    wrap="word",
    yscrollcommand=ticket_scrollbar.set
)

ticket_scrollbar.config(command=ticket_text.yview)

ticket_scrollbar.pack(side="right", fill="y")

ticket_text.pack(
    side="left",
    fill="both",
    expand=True
)

ticket_text.insert(
    tk.END,
    "Your digital ticket will appear here after booking."
)

ticket_text.config(state="disabled")


# =====================================
# START APPLICATION
# =====================================

bookings = load_bookings()

update_seats()

root.mainloop()
