from tkinter import Text

class Logger:
    text: Text

    def set_text(self, text: Text):
        self.text = text
        self.text.tag_configure("error", foreground="red")

    def log(self, text: str, tags: list[str] = []):
        self.text['state'] = 'normal'
        self.text.insert('end', f'{text}\n', tags)
        self.text['state'] = 'disabled'

    def clear(self):
        self.text['state'] = 'normal'
        self.text.delete('1.0', 'end')
        self.text.insert('end', 'Logs:\n')
        self.text['state'] = 'disabled'
        pass