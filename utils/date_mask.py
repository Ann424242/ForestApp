from tkinter import ttk


class DateEntry(ttk.Entry):
   
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.bind("<KeyRelease>", self._format)
        self.bind("<FocusOut>", self._format)
        self.bind("<<Paste>>", lambda _e: self.after(10, self._format))

    def _format(self, _event=None):
        digits = "".join(ch for ch in self.get() if ch.isdigit())
        digits = digits[:8]

        parts = []
        if len(digits) >= 4:
            parts.append(digits[:4])
            rest = digits[4:]
        else:
            parts.append(digits)
            rest = ""

        if len(rest) >= 2:
            parts.append(rest[:2])
            rest = rest[2:]
        else:
            if rest:
                parts.append(rest)
            rest = ""

        if rest:
            parts.append(rest[:2])

        formatted = "-".join(parts)

        if self.get() != formatted:
            self.delete(0, "end")
            self.insert(0, formatted)
            self.icursor("end")

    def get_date(self) -> str:
        """Возвращает строку в формате ГГГГ-ММ-ДД"""
        return self.get().strip()