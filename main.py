import os
import sys
import tkinter as tk
import tkinter.font as tkFont
from tkinter import ttk

from PIL import Image, ImageTk

from doc import document

debug = False


class attachments_item:
    def __init__(
        self,
        name: str,
        filename: str,
        size: int,
        desc: str,
        attachments_Frame: tk.Frame,
    ):
        self.name = name
        self.filename = filename
        self.filesize = size
        self.description = desc
        self.parent = attachments_Frame

        self.human_readable_size = self.sizeof_fmt(self.filesize)

    # Found this function on stack overflow
    # https://stackoverflow.com/questions/1094841/get-a-human-readable-version-of-a-file-size
    def sizeof_fmt(self, num, suffix="B"):
        for unit in ("", "Ki", "Mi", "Gi", "Ti", "Pi", "Ei", "Zi"):
            if abs(num) < 1024.0:
                return f"{num:3.1f}{unit}{suffix}"
            num /= 1024.0
        return f"{num:.1f}Yi{suffix}"

    def make_text(self) -> str:
        text = f"Name: {self.name}\n"
        if not self.name == self.filename:
            text += f"Filename: {self.filename}\n"
        text += f"Size: {self.human_readable_size}"
        if not self.description == "":
            text += "\nDescription: \n   "
            text += self.description

        return text

    def attachments_frame(self) -> ttk.Label:
        outLabel = ttk.Label(
            self.parent,
            background="#f2e9e1",
            text=self.make_text(),
            font="Times 20 normal",
        )

        return outLabel


class state:
    class toc_item:
        def __init__(
            self, level: int, page: int, title: str, toc_Frame: tk.Frame, pc_func
        ) -> None:
            self.level = level
            self.page = page
            self.title = title
            self.parent = toc_Frame
            self.pc_func = pc_func

            self.tocFrame = self.build_tocFrame()

            self.tocFrame.bind("<Enter>", self.on_hover)
            self.tocFrame.bind("<Leave>", self.off_hover)
            self.tocFrame.bind("<Button-1>", self.clickHandler)

        def clickHandler(self, event):
            if debug:
                print("Click handler triggered")
            self.pc_func(self.page - 1)

        def tocString(self) -> str:
            return f"{str('-' * (self.level)) + str(2 * ' ' * (self.level))}{self.title} (P: {self.page})"

        def build_tocFrame(self) -> tk.Label:
            label = tk.Label(
                self.parent,
                text=self.tocString(),
                font=("Times New Roman", 16),
                pady=5,
                padx=5,
                fg=("#575279" if (self.level == 1) else "#797593"),
                # bg=("#f2e9e1" if self.page - 1 != client_page else "#286983"),
                bg="#f2e9e1",
                anchor="w",
            )
            return label

        def on_hover(self, event):
            print(f"On hover triggered for item {self.title}")
            self.tocFrame.configure(bg="#dfdad9")

        def off_hover(self, event):
            self.tocFrame.configure(bg="#f2e9e1")

    def __init__(self, doc: document):
        self.doc = doc
        self.n_pages = self.doc.number_of_pages
        self.current_page = 0

        self.root = tk.Tk()

        self.style = ttk.Style()
        self.style.configure("TNotebook", background="#fffaf3", foreground="#575279")
        self.style.configure("TNotebook.tab", background="#fffaf3", foreground="")

        self.style.configure("TSeparator", background="#797593")

        self.root.title("zbpdf")
        self.root.geometry("500x400")
        self.root["bg"] = "#faf4ed"

        self.topbar = tk.Label(
            text=f"{self.doc.path} - Page {self.current_page + 1}/{self.doc.number_of_pages}",
            bg="#fffaf3",
        )
        self.topbar.pack(side=tk.TOP, fill="x", pady=0)
        topsep = ttk.Separator(self.root, orient="horizontal")
        topsep.pack(side=tk.TOP, fill="x")

        self.sidebar = ttk.Notebook()
        self.sidebar.pack(side=tk.LEFT, fill="y")

        self.image = self.doc.pages[self.current_page]
        self.image = ImageTk.PhotoImage(self.image)

        self.image_label = tk.Label(
            self.root, image=self.image, bg="#faf4ed", anchor="center"
        )
        self.image_label.pack(side=tk.RIGHT, fill=tk.BOTH, padx=50)

        self.tocPanel = tk.Frame(self.sidebar, bg="#fffaf3")
        self.tocPanel.pack(side=tk.LEFT, fill=tk.Y)

        self.attachPanel = tk.Frame(self.sidebar, bg="#fffaf3")
        self.attachPanel.pack(side=tk.LEFT, fill=tk.Y)

        self.build_tocPanel()
        self.build_attachPanel()

        self.sidebar.add(self.tocPanel, text="Table of Contents")
        self.sidebar.add(self.attachPanel, text="Attachments")

        self.do_bindings()

        self.root.mainloop()

    def change_page(self, page: int):
        self.current_page = page
        self.refresh()

    def do_bindings(self) -> None:
        # Down
        self.root.bind("<Down>", self.down_handler)
        self.root.bind("j", self.down_handler)

        # Up
        self.root.bind("k", self.up_handler)
        self.root.bind("<Up>", self.up_handler)

        # Top/Bottom
        self.root.bind("gg", self.to_top_handler)
        self.root.bind("G", self.to_bottom_handler)

        # Tab select
        self.root.bind("e", self.sidebar.select(0))  # Table of Contents

    def build_tocPanel(self):
        divider = ttk.Separator(self.tocPanel, orient="horizontal")
        divider.pack(fill=tk.X, side=tk.TOP)

        for heading in self.doc.toc():
            toc_item = self.toc_item(
                level=heading[0],
                title=heading[1],
                page=heading[2],
                toc_Frame=self.tocPanel,
                pc_func=self.change_page,
            )
            toc_item.tocFrame.pack(fill=tk.X)
            if debug:
                print(toc_item.tocString())

    def build_attachPanel(self):
        divider = ttk.Separator(self.tocPanel, orient="horizontal")
        divider.pack(fill=tk.X, side=tk.TOP)
        for attachment in self.doc.attachments():
            attachment_item = attachments_item(
                name=attachment["name"],
                filename=attachment["filename"],
                size=attachment["size"],
                desc=attachment["description"],
                attachments_Frame=self.attachPanel,
            )
            attachment_item.attachments_frame().pack(fill=tk.X)

    def refresh(self) -> None:
        self.image = self.doc.pages[self.current_page]
        self.image = ImageTk.PhotoImage(self.image)
        self.image_label.configure(image=self.image)
        self.topbar.configure(
            text=f"{self.doc.path} - Page {self.current_page + 1}/{self.doc.number_of_pages}",
        )

    def down_handler(self, event) -> None:
        if debug:
            print("Down handler triggered")
        if self.current_page < self.n_pages - 1:
            self.current_page += 1
        self.refresh()

    def up_handler(self, event) -> None:
        if debug:
            print("Up handler triggered")
        if self.current_page > 0:
            self.current_page -= 1
        self.refresh()

    def to_top_handler(self, event) -> None:
        self.current_page = 0
        self.refresh()

    def to_bottom_handler(self, event) -> None:
        self.current_page = self.n_pages - 1
        self.refresh()


def main():
    path = sys.argv[1]
    if not os.path.isfile(path):
        print(f"File not found: {path}")
        sys.exit(1)
    elif not path.endswith(".pdf"):
        print(f"Invalid file type: {path} (must be a PDF)")
        sys.exit(1)

    print(f"Startup, opening {path}")
    doc = document(path)

    app_state = state(doc)


if __name__ == "__main__":
    main()
