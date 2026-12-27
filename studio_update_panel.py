"""Nonblocking, Hungarian GitHub update page for Padlizsán Studio."""
import json
import queue
import shutil
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox
import tempfile
import webbrowser

from studio_version import VERSION, DISPLAY_VERSION
import studio_update as u

PREFS_FILE=Path.home()/".padlizsan_studio_update.json"


class UpdatePanel:
    def __init__(self,host,parent,colors):
        self.host=host
        self.root=host.root
        self.colors=colors
        self.candidate=None
        self.stage=None
        self.busy=False
        self.events=queue.Queue()
        self.auto_notice=False
        self.app_root=u.installed_root()
        try:
            prefs=json.loads(PREFS_FILE.read_text(encoding="utf-8"))
            if not isinstance(prefs,dict):prefs={}
        except (OSError,ValueError):
            prefs={}
        self.repo=tk.StringVar(value=str(prefs.get("repo",u.DEFAULT_REPO)))
        self.pre=tk.BooleanVar(value=bool(prefs.get("prerelease","-" in VERSION)))
        self.auto=tk.BooleanVar(value=bool(prefs.get("auto_check",False)))
        self.status=tk.StringVar(value="Még nem ellenőrizted a GitHub-kiadásokat.")
        self.available=tk.StringVar(value="–")
        self.detail=tk.StringVar(value="")
        page=host._make_scrollable_page(parent)
        overview=host._card(page,"Szoftverfrissítés")
        cards=tk.Frame(overview,bg=colors["mantle"])
        cards.pack(fill="x")
        cards.columnconfigure((0,1),weight=1,uniform="update")
        for idx,(title,var,color) in enumerate((
            ("Telepített verzió",DISPLAY_VERSION,colors["mauve"]),
            ("Elérhető új verzió",self.available,colors["project_blue"]))):
            card=tk.Frame(cards,bg=colors["surface0"])
            card.grid(row=0,column=idx,sticky="nsew",padx=(0,5) if idx==0 else (5,0))
            tk.Label(card,text=title,bg=colors["surface0"],fg=colors["subtext0"],anchor="w").pack(fill="x",padx=12,pady=(10,3))
            options={"textvariable":var} if idx else {"text":var}
            tk.Label(card,**options,bg=colors["surface0"],fg=color,font=("Segoe UI",18,"bold"),anchor="w").pack(fill="x",padx=12,pady=(0,10))
        self.status_label=tk.Label(overview,textvariable=self.status,bg=colors["mantle"],fg=colors["text"],justify="left",anchor="w",font=("Segoe UI",11,"bold"))
        self.status_label.pack(fill="x",pady=(12,3))
        self.status_label.bind("<Configure>",lambda e:self.status_label.configure(wraplength=max(100,e.width-4)))
        self.progress=ttk.Progressbar(overview,mode="determinate",maximum=100)
        self.progress.pack(fill="x",pady=(6,3))
        tk.Label(overview,textvariable=self.detail,bg=colors["mantle"],fg=colors["subtext0"],anchor="w").pack(fill="x")
        actions=tk.Frame(overview,bg=colors["mantle"])
        actions.pack(fill="x",pady=(12,0))
        self.check_btn=ttk.Button(actions,text="Frissítések keresése",style="Primary.TButton",command=self.check)
        self.check_btn.pack(side="left",padx=(0,7))
        self.download_btn=ttk.Button(actions,text="Letöltés",command=self.download)
        self.download_btn.pack(side="left",padx=(0,7))
        self.install_btn=ttk.Button(actions,text="Telepítés és újraindítás",style="Primary.TButton",command=self.install)
        self.install_btn.pack(side="left")
        self.release_btn=ttk.Button(actions,text="Kiadás a GitHubon",command=lambda:webbrowser.open(self.candidate.web_url) if self.candidate else None)
        self.release_btn.pack(side="right")
        settings=host._card(page,"GitHub-beállítások")
        row=host._row(settings,"GitHub-tároló")
        self.repo_entry=ttk.Entry(row,textvariable=self.repo)
        self.repo_entry.pack(side="left",fill="x",expand=True,padx=(0,6))
        self.save_btn=ttk.Button(row,text="Mentés",command=self.save)
        self.save_btn.pack(side="left")
        self.pre_box=ttk.Checkbutton(settings,text="ALPHA, BETA és RC kiadások is",variable=self.pre)
        self.pre_box.pack(anchor="w",pady=(8,4))
        self.auto_box=ttk.Checkbutton(settings,text="Automatikus verzióellenőrzés programindításkor (csak értesítés)",variable=self.auto)
        self.auto_box.pack(anchor="w",pady=(0,4))
        note="Csak nyilvános, megbízható GitHub-tároló. A program nem kér GitHub API-kulcsot, és nem küld Torii vagy GPT-kulcsot."
        if self.app_root is None:
            note+=" Az automatikus telepítéshez a Studio saját Windows x64 EXE-jét kell használni; az install.bat egyszeri futtatása szükséges."
        else:
            note+=" A frissítés a kész alkalmazást cseréli. Az előző verzió mentése és a fordítási adatok megmaradnak."
        lbl=tk.Label(settings,text=note,justify="left",anchor="w",bg=colors["mantle"],fg=colors["overlay1"])
        lbl.pack(fill="x",pady=(5,0));lbl.bind("<Configure>",lambda e:lbl.configure(wraplength=max(100,e.width-4)))
        notes=host._card(page,"Kiadási megjegyzések")
        self.notes=tk.Text(notes,height=12,wrap="word",bg=colors["crust"],fg=colors["text"],relief="flat",font=("Segoe UI",10),padx=10,pady=8,state="disabled")
        sb=ttk.Scrollbar(notes,orient="vertical",command=self.notes.yview)
        sb.pack(side="right",fill="y");self.notes.pack(side="left",fill="both",expand=True)
        self.notes.configure(yscrollcommand=sb.set)
        last=u.update_result()
        if last:
            if last.get("ok"):
                self.status.set(f"Frissítés sikeres: {last.get('version','')}")
            else:
                self.status.set("A legutóbbi frissítés nem sikerült. A korábbi programverzió megmaradt, ha a visszaállítás sikeres volt.")
            self.detail.set(str(last.get("message",""))[:300])
        self.repo.trace_add("write",self._invalidate)
        self.pre.trace_add("write",self._invalidate)
        self._buttons()
        self.root.after(150,self.poll)
        if self.auto.get():
            self.root.after(2500,lambda:self.check(automatic=True))

    def _notes(self,text):
        self.notes.configure(state="normal");self.notes.delete("1.0","end")
        self.notes.insert("1.0",text);self.notes.configure(state="disabled")

    def _buttons(self):
        for widget in (self.check_btn,self.repo_entry,self.pre_box,self.auto_box,self.save_btn):
            widget.configure(state="disabled" if self.busy else "normal")
        self.download_btn.configure(state="normal" if not self.busy and self.candidate and self.app_root and not self.stage else "disabled")
        self.install_btn.configure(state="normal" if not self.busy and self.stage and self.app_root else "disabled")
        self.release_btn.configure(state="normal" if self.candidate else "disabled")

    def _discard_stage(self):
        if self.stage is not None:
            path=self.stage
            self.stage=None
            if self.app_root and path.parent==self.app_root.parent and path.name.startswith(".padlizsan-update-"):
                shutil.rmtree(path,ignore_errors=True)

    def _invalidate(self,*_):
        if not self.busy:
            self._discard_stage()
            self.candidate=None
            self.available.set("–")
            self._notes("")
            self.status.set("Ellenőrizd a kiválasztott GitHub-kiadásokat.")
            self._buttons()

    def save(self,quiet=False):
        try:
            repo=u.normalize_repo(self.repo.get())
            data={"repo":repo,"prerelease":self.pre.get(),"auto_check":self.auto.get()}
            with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=PREFS_FILE.parent,delete=False) as f:
                tmp=Path(f.name);json.dump(data,f,ensure_ascii=False,indent=2)
            try:tmp.replace(PREFS_FILE)
            finally:tmp.unlink(missing_ok=True)
            if not quiet:self.status.set("Frissítési beállítások mentve.")
            return repo
        except (OSError,u.UpdateError) as e:
            self.status.set(str(e));return None

    def _work(self,kind,fn):
        self.busy=True
        self._buttons()
        def worker():
            try:
                self.events.put((kind,fn()))
            except Exception as e:
                self.events.put(("error",str(e)[:800]))
        threading.Thread(target=worker,daemon=True).start()

    def check(self,automatic=False):
        if self.busy:return
        repo=self.save(quiet=True)
        if repo is None:return
        self._discard_stage();self.candidate=None
        self.available.set("–");self._notes("");self.progress.configure(value=0)
        self.detail.set("");self.status.set("GitHub-kiadások ellenőrzése…")
        self.auto_notice=automatic
        pre=self.pre.get()
        self._work("checked",lambda:u.find_update(repo,pre))

    def download(self):
        if self.busy or not self.candidate or not self.app_root:return
        release=self.candidate
        if self.host._is_translation_running():
            messagebox.showwarning("Frissítés","Várd meg a fordítás befejezését.",parent=self.root);return
        if not messagebox.askyesno("GitHub-frissítés",f"Letöltöd a(z) {release.tag} verziót?\n\nForrás: {release.repo}\nCsak megbízható kiadást telepíts.",parent=self.root):return
        self.status.set("Frissítés letöltése…");self.progress.configure(value=0)
        self.detail.set("")
        last=[0.0]
        def progress(name,done,total):
            now=time.monotonic()
            if now-last[0]>.1 or done==total:
                last[0]=now;self.events.put(("progress",(name,done,total)))
        self._work("downloaded",lambda:u.download_release(release,self.app_root,progress))

    def install(self):
        if self.busy or self.stage is None or self.app_root is None:return
        if self.host._is_image_joiner_running():
            messagebox.showwarning("Frissítés","Várd meg a képösszefűzés befejezését, majd telepítsd a frissítést.",parent=self.root);return
        if self.host._is_translation_running():
            messagebox.showwarning("Frissítés","A Studio fordít. Várd meg a befejezést, majd telepítsd a letöltött verziót.",parent=self.root);return
        if not messagebox.askyesno("Telepítés és újraindítás","A Studio elmenti a beállításokat, bezárul, és telepíti a frissítést. Az aktuális munkamenet számlálói és a nem mentett projektsor az újraindításkor elvesznek.\n\nFolytatod?",parent=self.root):return
        try:
            self.host._save_config()
            u.begin_install(self.app_root,self.stage)
        except Exception as e:
            self.status.set(str(e));return
        self.root.destroy()

    def poll(self):
        try:
            while True:
                kind,data=self.events.get_nowait()
                if kind=="progress":
                    name,done,total=data
                    self.progress.configure(value=100*done/max(1,total))
                    self.detail.set(f"{name}: {done/1024**2:.1f} / {total/1024**2:.1f} MB")
                    continue
                self.busy=False
                if kind=="checked":
                    self.candidate=data
                    if data is None:
                        self.status.set("Nincs újabb, ellenőrizhető Windows-kiadás a kiválasztott csatornán.")
                    else:
                        self.available.set(data.tag)
                        self.status.set("Új verzió elérhető!")
                        self.detail.set(f"{data.size/1024**2:.1f} MB · {data.published[:10]}")
                        self._notes(data.title+"\n\n"+(data.notes or "A kiadáshoz nincs megjegyzés."))
                        if self.auto_notice:
                            messagebox.showinfo("Padlizsán Studio",f"Új Studio-verzió: {data.tag}\nA Frissítések menüben letölthető.",parent=self.root)
                elif kind=="downloaded":
                    self.stage=data;self.progress.configure(value=100)
                    self.status.set("A frissítés ellenőrizve. Készen áll a telepítésre.")
                    self.detail.set("Kattints a Telepítés és újraindítás gombra.")
                elif kind=="error":
                    self.status.set("Frissítési hiba: "+data)
                    self.detail.set("")
                self._buttons()
        except queue.Empty:
            pass
        self.root.after(150,self.poll)
