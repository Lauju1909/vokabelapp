import wx
import webbrowser
import urllib.parse

# HINWEIS: Hier den Namen deines Repositories eintragen (z.B. "DeinName/Vokabel-App")
GITHUB_REPO = "Lauju1909/vokabelapp"

class ErrorReporterDialog(wx.Dialog):
    def __init__(self, parent, app_name="Vokabel-App"):
        super().__init__(parent, title=f"Fehler melden - {app_name}", size=(400, 350))
        self.app_name = app_name
        
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        lbl_info = wx.StaticText(panel, label="Beschreibe den Fehler. Du wirst zu GitHub weitergeleitet,\num den Fehler dort zu speichern (Account benötigt).")
        sizer.Add(lbl_info, 0, wx.ALL | wx.EXPAND, 10)
        
        lbl_title = wx.StaticText(panel, label="Kurzer Titel des Fehlers:")
        sizer.Add(lbl_title, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        self.txt_title = wx.TextCtrl(panel)
        sizer.Add(self.txt_title, 0, wx.ALL | wx.EXPAND, 10)
        
        lbl_desc = wx.StaticText(panel, label="Detaillierte Beschreibung:")
        sizer.Add(lbl_desc, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        self.txt_desc = wx.TextCtrl(panel, style=wx.TE_MULTILINE)
        sizer.Add(self.txt_desc, 1, wx.ALL | wx.EXPAND, 10)
        
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        btn_send = wx.Button(panel, label="An GitHub senden (Browser)")
        btn_send.Bind(wx.EVT_BUTTON, self.on_send)
        btn_sizer.Add(btn_send, 0, wx.ALL, 5)
        
        btn_cancel = wx.Button(panel, id=wx.ID_CANCEL, label="Abbrechen")
        btn_sizer.Add(btn_cancel, 0, wx.ALL, 5)
        
        sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 5)
        
        panel.SetSizer(sizer)
        self.Centre()
        
    def on_send(self, event):
        title = self.txt_title.GetValue().strip()
        desc = self.txt_desc.GetValue().strip()
        
        if not title:
            wx.MessageBox("Bitte gib einen Titel ein.", "Fehler", wx.ICON_WARNING)
            return
            
        full_title = f"[{self.app_name}] {title}"
        full_desc = f"**App:** {self.app_name}\n\n**Fehlerbeschreibung:**\n{desc}"
        
        params = urllib.parse.urlencode({
            'title': full_title,
            'body': full_desc
        })
        url = f"https://github.com/{GITHUB_REPO}/issues/new?{params}"
        
        try:
            webbrowser.open(url)
            wx.MessageBox("Dein Browser wurde geöffnet. Bitte schließe das Issue dort ab.", "Info", wx.ICON_INFORMATION)
            self.EndModal(wx.ID_OK)
        except Exception as e:
            wx.MessageBox(f"Fehler beim Öffnen des Browsers: {e}", "Fehler", wx.ICON_ERROR)

def show_error_reporter(parent, app_name):
    dlg = ErrorReporterDialog(parent, app_name)
    dlg.ShowModal()
    dlg.Destroy()
