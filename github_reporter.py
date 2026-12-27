import json
import urllib.request
import wx

VPS_FEEDBACK_API = "https://lauju.185-133-50-189.sslip.io/api/feedback"


class ErrorReporterDialog(wx.Dialog):
    def __init__(self, parent, app_name="Vokabel-App"):
        super().__init__(parent, title=f"Fehler melden - {app_name}", size=(440, 360))
        self.app_name = app_name

        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)

        lbl_info = wx.StaticText(
            panel,
            label="Beschreibe den Fehler. Der Bericht wird direkt an Laujus Server gesendet\n(kein GitHub-Konto erforderlich).",
        )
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

        btn_send = wx.Button(panel, label="Direkt an Server senden")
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

        payload = json.dumps({
            "app": "vokabel",
            "type": "bug_report",
            "title": f"[{self.app_name}] {title}",
            "message": desc or title,
            "platform": "windows",
        }).encode("utf-8")

        req = urllib.request.Request(
            VPS_FEEDBACK_API,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status not in (200, 201):
                    raise RuntimeError(f"HTTP {resp.status}")
            wx.MessageBox("Danke! Dein Fehlerbericht wurde direkt auf Laujus Server gespeichert.", "Gesendet", wx.ICON_INFORMATION)
            self.EndModal(wx.ID_OK)
        except Exception as e:
            wx.MessageBox(f"Senden fehlgeschlagen (Internet prüfen): {e}", "Fehler", wx.ICON_ERROR)


def show_error_reporter(parent, app_name):
    dlg = ErrorReporterDialog(parent, app_name)
    dlg.ShowModal()
    dlg.Destroy()
