"""Material-inspired UI for the existing unified agent. No action logic here."""
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk

BG=('#F0F3FA','#10131C')
PANEL=('#FFFFFF','#1B202D')
RAIL=('#E5EAF5','#151925')
FIELD=('#F4F6FC','#242A39')
TEXT=('#192239','#ECF0FA')
MUTED=('#596780','#A9B5CB')
BORDER=('#D5DEEF','#353D50')
PRIMARY=('#4F58C9','#B5B8FF')
ON_PRIMARY=('#FFFFFF','#20245C')
HOVER=('#424CB3','#A2A6F1')
SECOND=('#E3E8FA','#2C3550')
SECOND_HOVER=('#D5DDF6','#3C4765')
DANGER=('#AD374A','#FFB5BD')

def color(pair,dark):return pair[int(bool(dark))]

class Button(ctk.CTkButton):
    # Existing controller uses Tk's config() alias.
    def config(self,**kw):return self.configure(**kw)

class ModernUI:
    def label(self,p,text='',size=13,muted=False,weight='normal',**kw):
        return ctk.CTkLabel(p,text=text,font=ctk.CTkFont(family='Segoe UI',size=size,weight=weight),
                            text_color=MUTED if muted else TEXT,anchor='w',**kw)
    def action(self,p,text,cmd,accent=False,controlled=True,width=100):
        b=Button(p,text=text,command=cmd,width=width,height=36,corner_radius=14,
                 font=ctk.CTkFont(family='Segoe UI',size=13,weight='bold' if accent else 'normal'),
                 fg_color=PRIMARY if accent else SECOND,hover_color=HOVER if accent else SECOND_HOVER,
                 text_color=ON_PRIMARY if accent else TEXT)
        if controlled:self.controls.append(b)
        return b
    def card(self,p,**kw):
        return ctk.CTkFrame(p,fg_color=PANEL,corner_radius=20,border_width=1,border_color=BORDER,**kw)
    def build(self):
        ctk.set_appearance_mode('dark' if self.dark else 'light')
        self.columnconfigure(1,weight=1);self.rowconfigure(0,weight=1)
        self.sidebar=ctk.CTkFrame(self,fg_color=RAIL,corner_radius=0,width=210)
        self.sidebar.grid(row=0,column=0,sticky='nsew');self.sidebar.grid_propagate(False)
        self.sidebar.columnconfigure(0,weight=1);self.sidebar.rowconfigure(9,weight=1)
        brand=ctk.CTkFrame(self.sidebar,fg_color='transparent')
        brand.grid(row=0,column=0,sticky='ew',padx=16,pady=(22,12))
        self.label(brand,'✦  SkyAgent',23,weight='bold').pack(anchor='w')
        self.label(brand,'LOCAL AI  /  5.0',11,muted=True,weight='bold').pack(anchor='w',pady=(3,0))
        self.action(self.sidebar,'＋  Новый чат',self.clear,True).grid(row=1,column=0,sticky='ew',padx=16,pady=6)
        self.label(self.sidebar,'ИНСТРУМЕНТЫ',11,muted=True,weight='bold').grid(row=2,column=0,sticky='w',padx=19,pady=(18,4))
        for row,(txt,cmd) in enumerate([
            ('Анализ окна',lambda:self.send(screen_only=True)),
            ('Настройки LM Studio',self.setup_dialog),
            ('Проверить компьютер',lambda:self.fill('Проверь состояние компьютера')),
            ('Сохранить чат',self.export_chat),
            ('Озвучить ответ',self.speak)],3):
            self.action(self.sidebar,txt,cmd).grid(row=row,column=0,sticky='ew',padx=16,pady=4)
        self.action(self.sidebar,'Мини-окно',self.compact,controlled=False).grid(row=8,column=0,sticky='ew',padx=16,pady=4)
        self.label(self.sidebar,'ПРИВАТНОСТЬ',11,muted=True,weight='bold').grid(row=10,column=0,sticky='w',padx=19,pady=(8,2))
        self.label(self.sidebar,'Локальный API\nДействия с подтверждением',11,muted=True,justify='left',wraplength=174).grid(row=11,column=0,sticky='w',padx=19,pady=(0,12))
        main=ctk.CTkFrame(self,fg_color='transparent',corner_radius=0)
        main.grid(row=0,column=1,sticky='nsew',padx=18,pady=14)
        main.columnconfigure(0,weight=1);main.rowconfigure(3,weight=1)
        header=ctk.CTkFrame(main,fg_color='transparent')
        header.grid(row=0,column=0,sticky='ew',pady=(0,10));header.columnconfigure(0,weight=1)
        brand2=ctk.CTkFrame(header,fg_color='transparent')
        brand2.grid(row=0,column=0,sticky='ew')
        self.label(brand2,'Твой AI-помощник',24,weight='bold').pack(anchor='w')
        self.label(brand2,'Один чат · голос · управление Windows',12,muted=True).pack(anchor='w')
        self.action(header,'Тема',self.toggle_theme,controlled=False,width=70).grid(row=0,column=1,padx=(4,4))
        self.action(header,'Вид',self.compact,controlled=False,width=65).grid(row=0,column=2)
        info=self.card(main)
        info.grid(row=1,column=0,sticky='ew',pady=(0,10));info.columnconfigure(0,weight=1)
        self.label(info,'АКТИВНАЯ МОДЕЛЬ',10,muted=True,weight='bold').grid(row=0,column=0,sticky='w',padx=14,pady=(9,2))
        self.models=self.combo(info,self.model,width=22)
        self.models.grid(row=1,column=0,sticky='ew',padx=(14,8),pady=(0,9),ipady=3)
        self.action(info,'Подключить',self.connect,True,width=100).grid(row=1,column=1,padx=(0,8),pady=(0,9))
        self.action(info,'LM Studio',self.setup_dialog,width=92).grid(row=1,column=2,padx=(0,12),pady=(0,9))
        self.label(info,textvariable=self.metrics,size=11,muted=True).grid(row=2,column=0,columnspan=3,sticky='w',padx=14,pady=(0,8))
        tools=ctk.CTkFrame(main,fg_color='transparent')
        tools.grid(row=2,column=0,sticky='ew',pady=(0,9));tools.columnconfigure(1,weight=1)
        self.label(tools,'Окно',12,muted=True).grid(row=0,column=0,padx=(2,8))
        self.target_combo=self.combo(tools,self.target_var,width=20);self.target_combo.grid(row=0,column=1,sticky='ew',ipady=3,padx=(0,7))
        self.action(tools,'Окна',self.refresh_windows,width=70).grid(row=0,column=2,padx=(0,6))
        self.action(tools,'Активировать',self.activate,width=95).grid(row=0,column=3)
        chat=self.card(main)
        chat.grid(row=3,column=0,sticky='nsew',pady=(0,10));chat.columnconfigure(0,weight=1);chat.rowconfigure(1,weight=1)
        self.label(chat,'ДИАЛОГ',11,muted=True,weight='bold').grid(row=0,column=0,sticky='w',padx=17,pady=(10,4))
        self.log=tk.Text(chat,wrap='word',state='disabled',height=4,font=('Segoe UI',11),padx=18,pady=10,relief='flat',borderwidth=0,highlightthickness=0)
        self.log.grid(row=1,column=0,sticky='nsew',padx=(10,5),pady=(0,12))
        scroll=ctk.CTkScrollbar(chat,command=self.log.yview);scroll.grid(row=1,column=1,sticky='ns',padx=(0,8),pady=(0,12));self.log.config(yscrollcommand=scroll.set)
        status=ctk.CTkFrame(main,fg_color='transparent')
        status.grid(row=4,column=0,sticky='ew',pady=(0,5));status.columnconfigure(0,weight=1)
        self.label(status,textvariable=self.status,size=12,muted=True).grid(row=0,column=0,sticky='w')
        self.progress=ctk.CTkProgressBar(status,width=110,height=5,mode='indeterminate',progress_color=PRIMARY,fg_color=SECOND)
        self.progress.grid(row=0,column=1,padx=5);self.progress.set(0)
        compose=self.card(main)
        compose.grid(row=5,column=0,sticky='ew');compose.columnconfigure(0,weight=1)
        self.label(compose,'Что нужно сделать?',12,muted=True).grid(row=0,column=0,sticky='w',padx=15,pady=(10,2))
        self.entry=tk.Text(compose,height=3,wrap='word',font=('Segoe UI',12),relief='flat',borderwidth=0,highlightthickness=0,padx=10,pady=8)
        self.entry.grid(row=1,column=0,sticky='ew',padx=12,pady=(2,6));self.entry.bind('<Control-Return>',lambda e:(self.send(),'break')[1])
        bar=ctk.CTkFrame(compose,fg_color='transparent');bar.grid(row=2,column=0,sticky='ew',padx=12,pady=(2,8))
        bar.columnconfigure(3,weight=1)
        self.voice_btn=self.action(bar,'●  Голос',self.offline_voice,width=92);self.voice_btn.grid(row=0,column=0,padx=(0,5))
        self.voice_end_btn=self.action(bar,'Готово',self.finish_recording,controlled=False,width=68);self.voice_end_btn.grid(row=0,column=1,padx=(0,5));self.voice_end_btn.config(state='disabled')
        self.action(bar,'Win+H',self.dictate,width=66).grid(row=0,column=2)
        self.stop_btn=self.action(bar,'Стоп',self.stop,controlled=False,width=64);self.stop_btn.grid(row=0,column=4,padx=5);self.stop_btn.config(state='disabled')
        self.send_btn=self.action(bar,'Отправить  →',self.send,True,width=116);self.send_btn.grid(row=0,column=5)
        opts=ctk.CTkFrame(compose,fg_color='transparent');opts.grid(row=3,column=0,sticky='ew',padx=14,pady=(0,9))
        ctk.CTkCheckBox(opts,text='Озвучивать',variable=self.auto_speech,checkbox_width=18,checkbox_height=18,text_color=TEXT).pack(side='left',padx=(0,10))
        ctk.CTkCheckBox(opts,text='Поверх окон',variable=self.top,command=lambda:self.attributes('-topmost',self.top.get()),checkbox_width=18,checkbox_height=18,text_color=TEXT).pack(side='left')
        self.label(opts,'Ctrl+Enter  ·  Ctrl+Alt+Space',10,muted=True).pack(side='right')
        self.compact_mode=False
        self.append('SkyAgent','Привет! Чем помочь? Напиши запрос или нажми «Голос». Для работы с окнами я попрошу разрешение.')
    def theme(self):
        ctk.set_appearance_mode('dark' if self.dark else 'light')
        bg,panel,fg,muted,accent=[color(x,self.dark) for x in (BG,PANEL,TEXT,MUTED,PRIMARY)]
        self.configure(bg=bg)
        self.style.configure('.',background=bg,foreground=fg,font=('Segoe UI',10))
        self.style.configure('TFrame',background=bg)
        self.style.configure('TLabel',background=bg,foreground=fg)
        self.style.configure('TButton',padding=7,background=panel,foreground=fg)
        self.style.map('TButton',background=[('active',color(SECOND_HOVER,self.dark))])
        self.style.configure('TCombobox',fieldbackground=color(FIELD,self.dark),foreground=fg,arrowcolor=fg,padding=4)
        self.style.map('TCombobox',fieldbackground=[('readonly',color(FIELD,self.dark))],foreground=[('readonly',fg)])
        self.style.configure('TEntry',fieldbackground=color(FIELD,self.dark),foreground=fg)
        self.style.configure('TCheckbutton',background=bg,foreground=fg)
        self.option_add('*TCombobox*Listbox.background',panel)
        self.option_add('*TCombobox*Listbox.foreground',fg)
        self.log.config(bg=panel,fg=fg,insertbackground=fg,selectbackground='#5060A0',selectforeground='white')
        self.entry.config(bg=color(FIELD,self.dark),fg=fg,insertbackground=fg,selectbackground='#5060A0',selectforeground='white')
        self.log.tag_config('speaker',foreground=accent,font=('Segoe UI Semibold',11),spacing1=9,spacing3=5)
        self.log.tag_config('user_label',foreground=muted,font=('Segoe UI Semibold',11),justify='right',spacing1=9,spacing3=4)
        self.log.tag_config('user_body',background=color(SECOND,self.dark),foreground=fg,lmargin1=45,lmargin2=45,rmargin=7,spacing1=5,spacing3=5)
        self.log.tag_config('assistant_body',foreground=fg,spacing1=2,spacing3=4,rmargin=18)
        self.log.tag_config('error',foreground=color(DANGER,self.dark))
    def append(self,who,text,error=False):
        self.log.config(state='normal')
        is_user=who=='Ты'
        self.log.insert('end',who+'\n','user_label' if is_user else 'speaker')
        self.log.insert('end',str(text)+'\n\n','error' if error else ('user_body' if is_user else 'assistant_body'))
        self.log.config(state='disabled');self.log.see('end')
    def compact(self):
        if self.state()=='zoomed':self.state('normal')
        self.compact_mode=not self.compact_mode
        if self.compact_mode:
            self.sidebar.grid_remove();self.minsize(620,570);self.geometry('650x650')
            self.top.set(True);self.attributes('-topmost',True)
        else:
            self.sidebar.grid();self.minsize(960,620);self.geometry('1100x760')
            self.top.set(False);self.attributes('-topmost',False)
    def animate_busy(self,b):
        if b:self.progress.start()
        else:self.progress.stop();self.progress.set(0)
