import socket
import threading
import json
import customtkinter as ctk
from tkinter import messagebox
import hashlib

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

client = None
username = ""

EMOJI_FONT = ("Segoe UI Emoji", 16)

emoji_list = [
    "😀","😃","😄","😁","😆",
    "😂","🤣","😊","😍","😎",
    "🥰","😘","😜","🤔","😭",
    "👍","👏","🙏","🔥","❤️"
]

user_colors = {}
messages = {}

# ---------------------------
# generate user color
# ---------------------------
def get_color(name):
    h = hashlib.md5(name.encode()).hexdigest()
    return "#" + h[:6]


# ---------------------------
# LOGIN WINDOW
# ---------------------------
login = ctk.CTk()
login.title("Python Chat Login")
login.geometry("360x300")

title = ctk.CTkLabel(login,text="Python Chat",font=("Arial",26,"bold"))
title.pack(pady=25)

username_entry = ctk.CTkEntry(login,placeholder_text="Username",width=220)
username_entry.pack(pady=8)

ip_entry = ctk.CTkEntry(login,placeholder_text="Server IP",width=220)
ip_entry.pack(pady=8)

port_entry = ctk.CTkEntry(login,placeholder_text="Port",width=220)
port_entry.insert(0,"5000")
port_entry.pack(pady=8)


# ---------------------------
# connect
# ---------------------------
def start_chat():

    global client,username

    username = username_entry.get()
    host = ip_entry.get()
    port = port_entry.get()

    if username=="" or host=="" or port=="":
        messagebox.showwarning("Error","Please fill all fields")
        return

    try:

        port=int(port)

        client = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        client.connect((host,port))

    except:

        messagebox.showerror("Error","Cannot connect to server")
        return

    login.destroy()
    open_chat()


# ---------------------------
# CHAT WINDOW
# ---------------------------
def open_chat():

    root = ctk.CTk()
    root.title(f"Python Chat - {username}")
    root.geometry("760x560")

    # left panel
    left = ctk.CTkFrame(root,width=200)
    left.pack(side="left",fill="y",padx=5,pady=5)

    # right panel
    right = ctk.CTkFrame(root)
    right.pack(side="right",fill="both",expand=True,padx=5,pady=5)

    label = ctk.CTkLabel(left,text="ONLINE USERS",font=("Arial",16,"bold"))
    label.pack(pady=10)

    user_list = ctk.CTkTextbox(left,width=180,height=400,font=("Arial",13))
    user_list.pack(padx=8,pady=5,fill="y")
    user_list.configure(state="disabled")

    # chat box
    chat_box = ctk.CTkTextbox(right,font=("Segoe UI Emoji",14))
    chat_box.pack(fill="both",expand=True,padx=10,pady=10)
    chat_box.configure(state="disabled")

    typing_label = ctk.CTkLabel(right,text="")
    typing_label.pack()

    # input area
    input_frame = ctk.CTkFrame(right)
    input_frame.pack(fill="x",padx=10,pady=5)

    msg_entry = ctk.CTkEntry(
        input_frame,
        placeholder_text="Type a message...",
        font=("Segoe UI Emoji",14)
    )
    msg_entry.pack(side="left",fill="x",expand=True,padx=5,pady=10)


    # ---------------------------
    # functions
    # ---------------------------
    def exit_chat():
        try:
            client.close()
        except:
            pass
        root.destroy()


    def send_msg(event=None):

        msg = msg_entry.get()

        if msg:
            client.send(msg.encode())
            msg_entry.delete(0,"end")


    def send_typing(event=None):

        try:
            client.send("__typing__".encode())
        except:
            pass


    def add_chat(text,uid=None,msg_id=None):

        chat_box.configure(state="normal")

        pos = chat_box.index("end")

        if ":" in text:

        # แยก timestamp
            if text.startswith("["):
                time_part = text.split("]")[0] + "]"
                rest = text.split("] ",1)[1]
            else:
                time_part = ""
                rest = text

            name,message = rest.split(":",1)
            name=name.strip()
            message=message.strip()

            key = uid if uid else name

            if key not in user_colors:
                user_colors[key] = get_color(key)

        # -------------------
        # ข้อความของเรา
        # -------------------
            if name == username:

                chat_box.tag_config(key, foreground=user_colors[key], justify="right")

                chat_box.insert(
                    "end",
                    f"{time_part} {message} :{name}\n",
                    key
                )

        # -------------------
        # ข้อความคนอื่น
        # -------------------
            else:

                chat_box.tag_config(key, foreground=user_colors[key], justify="left")

                chat_box.insert(
                    "end",
                    f"{time_part} {name}: {message}\n",
                    key
                )

        else:
            chat_box.insert("end",text+"\n")

        if msg_id:
            messages[msg_id] = pos

        chat_box.configure(state="disabled")
        chat_box.see("end")


    def edit_message(mid,new_text):

        if mid not in messages:
            return

        pos = messages[mid]

        chat_box.configure(state="normal")
        chat_box.delete(pos,pos+" lineend")
        chat_box.insert(pos,new_text)
        chat_box.configure(state="disabled")


    def delete_message(mid):

        if mid not in messages:
            return

        pos = messages[mid]

        chat_box.configure(state="normal")
        chat_box.delete(pos,pos+" lineend +1c")
        chat_box.configure(state="disabled")


    def update_users(users):

        user_list.configure(state="normal")
        user_list.delete("1.0","end")

        for user in users:

            name = user["name"]
            uid = user["uid"]

            if uid not in user_colors:
                user_colors[uid] = get_color(uid)

            color = user_colors[uid]

            user_list.tag_config(uid, foreground=color)
            user_list.insert("end", name + "\n", uid)

        user_list.configure(state="disabled")


    def reset_ui():

        chat_box.configure(state="normal")
        chat_box.delete("1.0","end")
        chat_box.insert("end","[SYSTEM] Server ปิดแล้ว\n")
        chat_box.configure(state="disabled")

        user_list.configure(state="normal")
        user_list.delete("1.0","end")
        user_list.configure(state="disabled")

        user_colors.clear()


    # ---------------------------
    # emoji picker
    # ---------------------------
    def add_emoji(e):
        msg_entry.insert("end",e)


    def open_emoji():

        win = ctk.CTkToplevel(root)
        win.title("Emoji")
        win.geometry("300x230")

        frame = ctk.CTkFrame(win)
        frame.pack(padx=10,pady=10)

        row=0
        col=0

        for e in emoji_list:

            btn = ctk.CTkButton(
                frame,
                text=e,
                width=45,
                height=45,
                font=("Segoe UI Emoji",18),
                command=lambda emoji=e:(add_emoji(emoji),win.destroy())
            )

            btn.grid(row=row,column=col,padx=4,pady=4)

            col+=1

            if col==5:
                col=0
                row+=1


    # ---------------------------
    # receive thread
    # ---------------------------
    def receive():

        buffer=""

        while True:

            try:

                data = client.recv(1024).decode()

                if not data:
                    root.after(0,reset_ui)
                    break

                buffer+=data

                while "\n" in buffer:

                    line,buffer = buffer.split("\n",1)

                    if line=="NAME":
                        client.send(username.encode())
                        continue

                    packet=json.loads(line)

                    if packet["type"]=="chat":
                        root.after(0,add_chat,packet["data"],packet.get("uid"),packet.get("id"))

                    elif packet["type"]=="system":
                        root.after(0,add_chat,"[SYSTEM] "+packet["data"])

                    elif packet["type"]=="users":
                        root.after(0,update_users,packet["data"])

                    elif packet["type"]=="history":

                        for m in packet["data"]:
                            root.after(0,add_chat,m["text"],m.get("uid"),m.get("id"))

                    elif packet["type"]=="typing":

                        typing_label.configure(text=f"{packet['user']} is typing...")

                        root.after(
                            2000,
                            lambda: typing_label.configure(text="")
                        )

                    elif packet["type"]=="edit":

                        root.after(
                            0,
                            edit_message,
                            packet["id"],
                            packet["text"]
                        )

                    elif packet["type"]=="delete":

                        root.after(
                            0,
                            delete_message,
                            packet["id"]
                        )

            except:
                root.after(0,reset_ui)
                break


    # ---------------------------
    # buttons
    # ---------------------------
    exit_btn = ctk.CTkButton(
        input_frame,
        text="Exit",
        fg_color="red",
        width=70,
        command=exit_chat
    )
    exit_btn.pack(side="left",padx=5)

    emoji_btn = ctk.CTkButton(
        input_frame,
        text="😀",
        width=45,
        font=("Segoe UI Emoji",18),
        command=open_emoji
    )
    emoji_btn.pack(side="left",padx=5)

    send_btn = ctk.CTkButton(
        input_frame,
        text="Send",
        width=80,
        command=send_msg
    )
    send_btn.pack(side="right",padx=5)

    msg_entry.bind("<Return>",send_msg)
    msg_entry.bind("<Key>",send_typing)

    thread = threading.Thread(target=receive,daemon=True)
    thread.start()

    root.protocol("WM_DELETE_WINDOW",exit_chat)
    root.mainloop()


# ---------------------------
# connect button
# ---------------------------
connect_btn = ctk.CTkButton(
    login,
    text="Connect",
    width=180,
    command=start_chat
)

connect_btn.pack(pady=25)

login.mainloop()