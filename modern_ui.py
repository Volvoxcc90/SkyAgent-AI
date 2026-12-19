"""Material-inspired UI for the existing unified agent. No action logic here."""
import tkinter as tk
import math
import time
from tkinter import ttk
import customtkinter as ctk

# dark flag, background, card, rail, field, text, muted, border,
# primary, on-primary, hover, secondary, secondary hover, error.
PALETTES={
 'Midnight':(True,('#10131C','#1B202D','#151925','#242A39','#ECF0FA','#A9B5CB','#353D50','#B5B8FF','#20245C','#A2A6F1','#2C3550','#3C4765','#FFB5BD')),
 'Ocean':(True,('#081A26','#102B3B','#0D2130','#173647','#E1F7FF','#9EC2D3','#28495C','#70D6F4','#073545','#51C6E7','#1C4054','#2A5268','#FFB4AE')),
 'Emerald':(True,('#101C19','#1A3029','#12251F','#233D34','#E7F8ED','#A5C9B5','#36564B','#88E5AC','#123D29','#6ED398','#2D4B3C','#3B6050','#FFB4AE')),
 'Amethyst':(True,('#1C1428','#2B203D','#251A34','#36274B','#F5E9FF','#C7B3E0','#4E3B65','#D8B5FF','#392059','#C89EFA','#49325F','#5C4273','#FFB5BD')),
 'Graphite':(True,('#111111','#1F1F1F','#181818','#292929','#F2F2F2','#B5B5B5','#454545','#E4E4E4','#202020','#CCCCCC','#333333','#484848','#FFB4AE')),
 'Porcelain':(False,('#F0F3FA','#FFFFFF','#E5EAF5','#F4F6FC','#192239','#596780','#D5DEEF','#4F58C9','#FFFFFF','#424CB3','#E3E8FA','#D5DDF6','#AD374A')),
 'Sand':(False,('#F5EFE6','#FFFBF4','#EDE3D6','#F7F0E6','#32291E','#766656','#D8C9B8','#92582F','#FFFFFF','#794622','#EBDDCA','#DFCCB5','#A73344')),
 'Rose':(False,('#FBEFF3','#FFFAFC','#F4DFE7','#FAEAF0','#422A35','#795564','#E4C7D3','#A54974','#FFFFFF','#8E3860','#F0D5E2','#EAC1D5','#A73344')),
}
def valid_theme(name):return name if name in PALETTES else 'Midnight'
def select_colors(name):
    global BG,PANEL,RAIL,FIELD,TEXT,MUTED,BORDER,PRIMARY,ON_PRIMARY,HOVER,SECOND,SECOND_HOVER,DANGER
    BG,PANEL,RAIL,FIELD,TEXT,MUTED,BORDER,PRIMARY,ON_PRIMARY,HOVER,SECOND,SECOND_HOVER,DANGER=[(x,x) for x in PALETTES[valid_theme(name)][1]]
select_colors('Midnight')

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
        return ctk.CTkFrame(p,fg_color=PANEL,bg_color=BG,corner_radius=20,border_width=1,border_color=BORDER,**kw)
    def build(self):
        select_colors(self.theme_name)
        ctk.set_appearance_mode('dark' if self.dark else 'light')
        self.configure(fg_color=BG)
        self.float_window=None
        self.columnconfigure(1,weight=1);self.rowconfigure(0,weight=1)
        self.sidebar=ctk.CTkFrame(self,fg_color=RAIL,bg_color=BG,corner_radius=0,width=210)
        self.sidebar.grid(row=0,column=0,sticky='nsew');self.sidebar.grid_propagate(False)
        self.sidebar.columnconfigure(0,weight=1);self.sidebar.rowconfigure(10,weight=1)
        brand=ctk.CTkFrame(self.sidebar,fg_color=RAIL,bg_color=RAIL,corner_radius=0)
        brand.grid(row=0,column=0,sticky='ew',padx=16,pady=(22,12))
        self.label(brand,'✦  SkyAgent',23,weight='bold').pack(anchor='w')
        self.label(brand,'LOCAL AI  /  5.3.2',11,muted=True,weight='bold').pack(anchor='w',pady=(3,0))
        self.action(self.sidebar,'＋  Новый чат',self.clear,True).grid(row=1,column=0,sticky='ew',padx=16,pady=6)
        self.label(self.sidebar,'ИНСТРУМЕНТЫ',11,muted=True,weight='bold').grid(row=2,column=0,sticky='w',padx=19,pady=(18,4))
        for row,(txt,cmd) in enumerate([
            ('Анализ окна',lambda:self.send(screen_only=True)),
            ('Настройки LM Studio',self.setup_dialog),
            ('Настройки голоса',self.select_microphone),
            ('Проверить компьютер',lambda:self.fill('Проверь состояние компьютера')),
            ('Сохранить чат',self.export_chat),
            ('Озвучить ответ',self.speak)],3):
            self.action(self.sidebar,txt,cmd).grid(row=row,column=0,sticky='ew',padx=16,pady=4)
        self.action(self.sidebar,'Мини-окно',self.compact,controlled=False).grid(row=9,column=0,sticky='ew',padx=16,pady=4)
        self.label(self.sidebar,'ПРИВАТНОСТЬ',11,muted=True,weight='bold').grid(row=11,column=0,sticky='w',padx=19,pady=(8,2))
        self.label(self.sidebar,'Локальный API\nДействия с подтверждением',11,muted=True,justify='left',wraplength=174).grid(row=12,column=0,sticky='w',padx=19,pady=(0,12))
        main=ctk.CTkFrame(self,fg_color=BG,bg_color=BG,corner_radius=0)
        main.grid(row=0,column=1,sticky='nsew',padx=18,pady=14)
        main.columnconfigure(0,weight=1);main.rowconfigure(3,weight=1)
        header=ctk.CTkFrame(main,fg_color=BG,bg_color=BG,corner_radius=0)
        header.grid(row=0,column=0,sticky='ew',pady=(0,10));header.columnconfigure(0,weight=1)
        brand2=ctk.CTkFrame(header,fg_color=BG,bg_color=BG,corner_radius=0)
        brand2.grid(row=0,column=0,sticky='ew')
        self.label(brand2,'Твой AI-помощник',24,weight='bold').pack(anchor='w')
        self.label(brand2,'Один чат · голос · управление Windows',12,muted=True).pack(anchor='w')
        self.action(header,'Темы',self.toggle_theme,controlled=False,width=76).grid(row=0,column=1,padx=(4,4))
        self.action(header,'Вид',self.compact,controlled=False,width=65).grid(row=0,column=2)
        self.action(header,'✦',self.open_float,controlled=False,width=38).grid(row=0,column=3,padx=(5,0))
        info=self.card(main)
        info.grid(row=1,column=0,sticky='ew',pady=(0,10));info.columnconfigure(0,weight=1)
        self.label(info,'АКТИВНАЯ МОДЕЛЬ',10,muted=True,weight='bold').grid(row=0,column=0,sticky='w',padx=14,pady=(9,2))
        self.models=self.combo(info,self.model,width=22)
        self.models.grid(row=1,column=0,sticky='ew',padx=(14,8),pady=(0,9),ipady=3)
        self.action(info,'Подключить',self.connect,True,width=100).grid(row=1,column=1,padx=(0,8),pady=(0,9))
        self.action(info,'LM Studio',self.setup_dialog,width=92).grid(row=1,column=2,padx=(0,12),pady=(0,9))
        self.label(info,textvariable=self.metrics,size=11,muted=True).grid(row=2,column=0,columnspan=3,sticky='w',padx=14,pady=(0,8))
        tools=ctk.CTkFrame(main,fg_color=BG,bg_color=BG,corner_radius=0)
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
        status=ctk.CTkFrame(main,fg_color=BG,bg_color=BG,corner_radius=0)
        status.grid(row=4,column=0,sticky='ew',pady=(0,5));status.columnconfigure(0,weight=1)
        self.label(status,textvariable=self.status,size=12,muted=True).grid(row=0,column=0,sticky='w')
        self.progress=ctk.CTkProgressBar(status,width=110,height=5,mode='indeterminate',progress_color=PRIMARY,fg_color=SECOND)
        self.progress.grid(row=0,column=1,padx=5);self.progress.configure(mode='determinate');self.progress.set(0)
        compose=self.card(main)
        compose.grid(row=5,column=0,sticky='ew');compose.columnconfigure(0,weight=1)
        self.label(compose,'Что нужно сделать?',12,muted=True).grid(row=0,column=0,sticky='w',padx=15,pady=(10,2))
        self.entry=tk.Text(compose,height=3,wrap='word',font=('Segoe UI',12),relief='flat',borderwidth=0,highlightthickness=0,padx=10,pady=8)
        self.entry.grid(row=1,column=0,sticky='ew',padx=12,pady=(2,6));self.entry.bind('<Control-Return>',lambda e:(self.send(),'break')[1])
        bar=ctk.CTkFrame(compose,fg_color=PANEL,bg_color=PANEL,corner_radius=0);bar.grid(row=2,column=0,sticky='ew',padx=12,pady=(2,8))
        bar.columnconfigure(3,weight=1)
        self.voice_btn=self.action(bar,'●  Голос',self.offline_voice,width=92);self.voice_btn.grid(row=0,column=0,padx=(0,5))
        self.voice_end_btn=self.action(bar,'Готово',self.finish_recording,controlled=False,width=68);self.voice_end_btn.grid(row=0,column=1,padx=(0,5));self.voice_end_btn.config(state='disabled')
        self.action(bar,'Win+H',self.dictate,width=66).grid(row=0,column=2)
        self.stop_btn=self.action(bar,'Стоп',self.stop,controlled=False,width=64);self.stop_btn.grid(row=0,column=4,padx=5);self.stop_btn.config(state='disabled')
        self.send_btn=self.action(bar,'Отправить  →',self.send,True,width=116);self.send_btn.grid(row=0,column=5)
        opts=ctk.CTkFrame(compose,fg_color=PANEL,bg_color=PANEL,corner_radius=0);opts.grid(row=3,column=0,sticky='ew',padx=14,pady=(0,9))
        ctk.CTkCheckBox(opts,text='Озвучивать',variable=self.auto_speech,checkbox_width=18,checkbox_height=18,text_color=TEXT).pack(side='left',padx=(0,10))
        ctk.CTkCheckBox(opts,text='Поверх окон',variable=self.top,command=lambda:self.attributes('-topmost',self.top.get()),checkbox_width=18,checkbox_height=18,text_color=TEXT).pack(side='left')
        self.label(opts,'Ctrl+Enter  ·  Ctrl+Alt+Space',10,muted=True).pack(side='right')
        self.compact_mode=False
        self.append('SkyAgent','Привет! Чем помочь? Напиши запрос или нажми «Голос». Для работы с окнами я попрошу разрешение.')
    def theme(self):
        ctk.set_appearance_mode('dark' if self.dark else 'light')
        bg,panel,fg,muted,accent=[color(x,self.dark) for x in (BG,PANEL,TEXT,MUTED,PRIMARY)]
        self.configure(fg_color=BG)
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
        if who in ('SkyAgent','Ошибка','Whisper','Система','Результат Windows','Действие','Ошибка действия'):self.float_feedback(text)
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
        if b:self.progress.configure(mode='indeterminate');self.progress.start()
        else:self.progress.stop();self.progress.configure(mode='determinate');self.progress.set(0)

    def theme_picker(self):
        if self.busy:return
        win=ctk.CTkToplevel(self);win.title('Цветовые темы');win.geometry('570x420');win.configure(fg_color=BG);win.transient(self);win.grab_set()
        self.label(win,'Выбери свой стиль',22,weight='bold').pack(anchor='w',padx=20,pady=(18,5))
        self.label(win,'8 палитр · настройки сохраняются',12,muted=True).pack(anchor='w',padx=20,pady=(0,12))
        grid=ctk.CTkFrame(win,fg_color=BG,corner_radius=0);grid.pack(fill='both',expand=True,padx=15,pady=8)
        grid.columnconfigure(0,weight=1);grid.columnconfigure(1,weight=1)
        def choose(name):
            win.destroy();self.after_idle(lambda:self.apply_palette(name))
        for i,(name,(_,p)) in enumerate(PALETTES.items()):
            Button(grid,text=('✓  ' if self.theme_name==name else '')+name,fg_color=p[1],bg_color=BG,text_color=p[4],hover_color=p[10],border_width=2,border_color=p[7],height=52,corner_radius=14,command=lambda n=name:choose(n)).grid(row=i//2,column=i%2,sticky='ew',padx=5,pady=5)
    def apply_palette(self,name,persist=True):
        """Recolor live widgets; never destroy/recreate the main UI."""
        if self.busy:return
        name=valid_theme(name)
        previous=PALETTES[self.theme_name][1]
        updated=PALETTES[name][1]
        self.close_float()
        self.theme_name=name;self.dark=PALETTES[name][0]
        select_colors(name)
        ctk.set_appearance_mode('dark' if self.dark else 'light')
        self.configure(fg_color=BG)
        def walk(parent):
            for widget in parent.winfo_children():
                if isinstance(widget,(ctk.CTkFrame,ctk.CTkButton,ctk.CTkLabel,ctk.CTkProgressBar,ctk.CTkCheckBox,ctk.CTkScrollbar,ctk.CTkEntry)):
                    options={}
                    for key in ('fg_color','bg_color','border_color','text_color','hover_color','progress_color','button_color','button_hover_color','checkmark_color'):
                        try:old=widget.cget(key)
                        except (ValueError,AttributeError,KeyError,TypeError):continue
                        if isinstance(old,(list,tuple)) and len(old)==2 and old[0]==old[1]:old=old[0]
                        if not isinstance(old,str):continue
                        matches=[n for n,c in enumerate(previous) if c.casefold()==old.casefold()]
                        if not matches:continue
                        # Porcelain uses white for panel and primary-button text.
                        if len(matches)>1:
                            role=8 if key=='text_color' and 8 in matches else matches[0]
                        else:role=matches[0]
                        options[key]=(updated[role],updated[role])
                    if options:widget.configure(**options)
                walk(widget)
        walk(self)
        self.theme()
        if persist:self.save()
    def has_float(self):
        w=getattr(self,'float_window',None)
        return w is not None and bool(w.winfo_exists())
    def open_float(self):
        if self.has_float():
            self.float_window.lift();self.float_window.focus_force();return
        w=ctk.CTkToplevel(self);self.float_window=w
        w.title('SkyAgent · быстрый помощник')
        w.configure(fg_color=BG);w.attributes('-topmost',True)
        w.overrideredirect(True)
        width,height=440,360
        x=max(0,(w.winfo_screenwidth()-width)//2);y=max(0,w.winfo_screenheight()-height-100)
        w.geometry(f'{width}x{height}+{x}+{y}')
        w.protocol('WM_DELETE_WINDOW',self.close_float)
        w.bind('<Escape>',lambda e:self.dismiss_float())
        shell=ctk.CTkFrame(w,fg_color=PANEL,bg_color=BG,corner_radius=24,border_width=1,border_color=BORDER)
        shell.pack(fill='both',expand=True,padx=2,pady=2)
        top=ctk.CTkFrame(shell,fg_color=PANEL,corner_radius=0);top.pack(fill='x',padx=14,pady=(12,4))
        title=self.label(top,'✦  SkyAgent',18,weight='bold');title.pack(side='left')
        def drag_start(e):self._float_drag=(e.x_root-w.winfo_x(),e.y_root-w.winfo_y())
        def drag(e):
            if hasattr(self,'_float_drag'):
                dx,dy=self._float_drag
                x=max(0,min(w.winfo_screenwidth()-120,e.x_root-dx))
                y=max(0,min(w.winfo_screenheight()-60,e.y_root-dy))
                w.geometry(f'+{x}+{y}')
        for widget in (top,title):
            widget.bind('<ButtonPress-1>',drag_start)
            widget.bind('<B1-Motion>',drag)
        self.action(top,'×',self.dismiss_float,controlled=False,width=34).pack(side='right',padx=(5,0))
        self.action(top,'↗',self.show_full,controlled=False,width=38).pack(side='right')
        self.float_wave=tk.Canvas(shell,height=52,bg=color(PANEL,self.dark),highlightthickness=0)
        self.float_wave.pack(fill='x',padx=16,pady=(3,0))
        self.label(shell,textvariable=self.status,size=11,muted=True,wraplength=390).pack(anchor='center',padx=12,pady=(0,5))
        self.float_answer=ctk.CTkTextbox(shell,height=96,corner_radius=14,fg_color=FIELD,text_color=TEXT,font=('Segoe UI',12),wrap='word')
        self.float_answer.pack(fill='both',expand=True,padx=12,pady=4)
        self.float_answer.insert('1.0',self.last_reply or 'Нажми «Голос» или введи запрос.')
        self.float_answer.configure(state='disabled')
        self.float_entry=ctk.CTkEntry(shell,placeholder_text='Спроси или дай команду…',fg_color=FIELD,border_color=BORDER,text_color=TEXT,height=40,corner_radius=14)
        self.float_entry.pack(fill='x',padx=12,pady=(5,3));self.float_entry.bind('<Return>',lambda e:(self.float_send(),'break')[1])
        row=ctk.CTkFrame(shell,fg_color=PANEL,corner_radius=0);row.pack(fill='x',padx=12,pady=(4,9))
        self.float_mic=self.action(row,'● Голос',self.float_voice,True,False,88);self.float_mic.pack(side='left',padx=(0,5))
        self.float_done=self.action(row,'Готово',self.finish_recording,False,False,68);self.float_done.pack(side='left',padx=(0,5))
        self.float_stop=self.action(row,'Стоп',self.stop,False,False,58);self.float_stop.pack(side='left')
        self.float_submit=self.action(row,'Отправить →',self.float_send,True,False,104);self.float_submit.pack(side='right')
        self._float_animation=None
        self.sync_float();w.lift();self.float_entry.focus_set();self.animate_float()
    def animate_float(self):
        if not self.has_float():return
        c=self.float_wave;c.delete('all')
        width=max(100,c.winfo_width());mid=width/2
        accent=color(PRIMARY,self.dark);muted=color(MUTED,self.dark)
        recording=self.voice_active and self.voice_end_btn.cget('state')=='normal'
        level=max(0,min(10,self.float_level)) if recording else 0
        phase=time.monotonic()*5
        for i in range(23):
            x=mid+(i-11)*9
            if recording:
                h=3+min(21,level*2.2)*(.25+.75*abs(math.sin(i*.71+phase)))*(1-abs(i-11)/15)
            elif self.busy:h=3+10*abs(math.sin(i*.6+phase))
            else:h=3+4*(1-abs(i-11)/12)
            c.create_line(x,26-h,x,26+h,fill=accent if recording or self.busy else muted,width=4,capstyle='round')
        self._float_animation=self.float_window.after(85,self.animate_float)
    def float_feedback(self,text):
        if not self.has_float():return
        self.float_answer.configure(state='normal')
        self.float_answer.delete('1.0','end');self.float_answer.insert('1.0',str(text))
        self.float_answer.configure(state='disabled')
    def float_clear_entry(self):
        if not self.has_float():return
        self.float_entry.configure(state='normal')
        self.float_entry.delete(0,'end')
        self.sync_float()
    def close_float(self):
        w=getattr(self,'float_window',None)
        if w is not None and w.winfo_exists():
            timer=getattr(self,'_float_animation',None)
            if timer is not None:
                try:w.after_cancel(timer)
                except tk.TclError:pass
            w.destroy()
        self.float_window=None;self._float_animation=None
    def dismiss_float(self):
        if self.voice_active:self.stop()
        self.close_float()
    def show_full(self):
        self.close_float();self.deiconify();self.lift();self.focus_force();self.entry.focus_set()
    def float_send(self):
        if self.busy:return
        text=self.float_entry.get().strip()
        if not text:return
        self.fill(text,focus=False)
        if len(self.verified)==1 and self.model.get() in self.verified and len(text)<=6000:
            self.float_clear_entry()
        self.float_feedback('Обрабатываю запрос…');self.send()
    def float_voice(self):
        if self.busy:return
        self.fill(self.float_entry.get(),focus=False)
        self.float_feedback('Слушаю…');self.offline_voice()
    def sync_float(self):
        if not self.has_float():return
        self.float_mic.configure(state='disabled' if self.busy else 'normal')
        self.float_submit.configure(state='disabled' if self.busy else 'normal')
        self.float_entry.configure(state='disabled' if self.busy else 'normal')
        self.float_done.configure(state=self.voice_end_btn.cget('state'))
        self.float_stop.configure(state=self.stop_btn.cget('state'))
