import tkinter as tk
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, ttk

from muda_imagem_9_16.conversion import (
    DEFAULT_COLOR,
    DEFAULT_OUTPUT,
    INPUT_EXTENSIONS,
    ConversionResult,
    convert_images,
)


class MudaImagemApp:
    def __init__(self, root: tk.Tk, executor: ThreadPoolExecutor) -> None:
        self.root = root
        self.executor = executor
        self.inputs: list[Path] = []
        self.custom_destination = False
        self.busy = False
        self.selection = tk.StringVar(value="Nenhuma imagem selecionada")
        self.destination = tk.StringVar()
        self.mode = tk.StringVar(value="blur")
        self.color = tk.StringVar(value=DEFAULT_COLOR)
        self.status = tk.StringVar()

        root.title("Muda Imagem")
        root.minsize(510, 390)
        root.columnconfigure(0, weight=1)
        panel = ttk.Frame(root, padding=24)
        panel.grid(sticky="ew")
        panel.columnconfigure(0, weight=1)

        ttk.Label(panel, text="Muda Imagem", font=("Segoe UI", 19, "bold")).grid(
            row=0, column=0, sticky="w",
        )
        ttk.Label(panel, text="Formato vertical · 1080 × 1920").grid(
            row=1, column=0, sticky="w", pady=(2, 18),
        )

        sources = ttk.Frame(panel)
        sources.grid(row=2, column=0, sticky="ew")
        ttk.Button(sources, text="Selecionar imagens…", command=self.choose_files).pack(
            side="left", padx=(0, 8),
        )
        ttk.Button(sources, text="Selecionar pasta…", command=self.choose_folder).pack(side="left")
        ttk.Label(panel, textvariable=self.selection, wraplength=435).grid(
            row=3, column=0, sticky="w", pady=(6, 16),
        )

        ttk.Label(panel, text="Pasta de destino").grid(row=4, column=0, sticky="w")
        destination_row = ttk.Frame(panel)
        destination_row.grid(row=5, column=0, sticky="ew", pady=(5, 16))
        destination_row.columnconfigure(0, weight=1)
        ttk.Entry(destination_row, textvariable=self.destination, state="readonly").grid(
            row=0, column=0, sticky="ew", padx=(0, 8),
        )
        ttk.Button(destination_row, text="Alterar…", command=self.choose_destination).grid(
            row=0, column=1,
        )

        modes = ttk.LabelFrame(panel, text="Enquadramento", padding=(10, 8))
        modes.grid(row=6, column=0, sticky="ew")
        for row, (value, text) in enumerate((
            ("blur", "Fundo desfocado"),
            ("pad", "Barras coloridas"),
            ("crop", "Corte central"),
        )):
            ttk.Radiobutton(
                modes, text=text, value=value, variable=self.mode, command=self.update_color_button,
            ).grid(row=row, column=0, sticky="w", pady=2)
        self.color_button = ttk.Button(modes, textvariable=self.color, command=self.choose_color)
        self.color_button.grid(row=1, column=1, padx=(8, 0), sticky="w")
        self.update_color_button()

        actions = ttk.Frame(panel)
        actions.grid(row=7, column=0, sticky="ew", pady=(18, 0))
        self.convert_button = ttk.Button(actions, text="Converter", command=self.start_conversion)
        self.convert_button.pack(side="right")
        self.convert_button.state(["disabled"])
        ttk.Label(actions, textvariable=self.status, wraplength=320).pack(side="left", padx=(0, 8))

    def choose_files(self) -> None:
        formats = " ".join(f"*{ext}" for ext in sorted(INPUT_EXTENSIONS))
        paths = filedialog.askopenfilenames(
            parent=self.root, title="Selecionar imagens",
            filetypes=[("Imagens", formats), ("Todos os arquivos", "*")],
        )
        if paths:
            inputs = [Path(path) for path in paths]
            label = inputs[0].name if len(inputs) == 1 else f"{len(inputs)} arquivos selecionados"
            self.set_inputs(inputs, label, inputs[0].parent)

    def choose_folder(self) -> None:
        folder = filedialog.askdirectory(parent=self.root, title="Selecionar pasta de imagens")
        if folder:
            path = Path(folder)
            self.set_inputs([path], f"Pasta: {path.name or path}", path)

    def set_inputs(self, inputs: list[Path], label: str, base_dir: Path) -> None:
        self.inputs = inputs
        self.selection.set(label)
        if not self.custom_destination:
            self.destination.set(str(base_dir / DEFAULT_OUTPUT))
        if not self.busy:
            self.convert_button.state(["!disabled"])

    def choose_destination(self) -> None:
        folder = filedialog.askdirectory(parent=self.root, title="Selecionar pasta de destino")
        if folder:
            self.destination.set(folder)
            self.custom_destination = True

    def update_color_button(self) -> None:
        self.color_button.state(["!disabled"] if self.mode.get() == "pad" else ["disabled"])

    def choose_color(self) -> None:
        _, color = colorchooser.askcolor(color=self.color.get(), parent=self.root)
        if color:
            self.color.set(color)

    def start_conversion(self) -> None:
        self.busy = True
        self.convert_button.state(["disabled"])
        self.status.set("Convertendo…")
        self.root.protocol("WM_DELETE_WINDOW", self.warn_conversion_in_progress)
        task = self.executor.submit(
            convert_images, self.inputs, Path(self.destination.get()),
            mode=self.mode.get(), color=self.color.get(),
        )
        self.check_conversion(task)

    def warn_conversion_in_progress(self) -> None:
        messagebox.showinfo("Muda Imagem", "Aguarde a conversão terminar.", parent=self.root)

    def check_conversion(self, task: Future[ConversionResult]) -> None:
        if not task.done():
            self.root.after(75, self.check_conversion, task)
            return

        self.busy = False
        self.convert_button.state(["!disabled"])
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        try:
            result = task.result()
        except Exception as error:
            self.status.set("A conversão falhou.")
            messagebox.showerror("Muda Imagem", str(error), parent=self.root)
            return

        if result.saved or result.errors:
            summary = f"Imagens salvas: {len(result.saved)}"
            if result.errors:
                summary += f" · Falhas: {len(result.errors)}"
        else:
            summary = "Nenhuma imagem compatível encontrada."
        if result.skipped:
            summary += f" · Ignorados: {result.skipped}"
        self.status.set(summary)

        if result.errors:
            details = "\n\n".join(result.errors[:5])
            if len(result.errors) > 5:
                details += f"\n\nMais {len(result.errors) - 5} falhas."
            messagebox.showwarning("Falhas na conversão", details, parent=self.root)


def main() -> None:
    root = tk.Tk()
    with ThreadPoolExecutor(max_workers=1) as executor:
        MudaImagemApp(root, executor)
        root.mainloop()


if __name__ == "__main__":
    main()
