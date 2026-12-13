"""Interactive desktop demo of the same tested QPSK engine."""
import argparse
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
from experiment import SAMPLE, generate_sample, read_image, restore, psnr

class Lab:
    def __init__(self, root):
        self.root=root; root.title('QPSK Image Transmission Lab | Live simulation'); root.geometry('1280x720'); root.configure(bg='#12243a')
        self.path=SAMPLE; self.db=tk.DoubleVar(value=4); self.basis=tk.StringVar(value='channel'); self.seed=2026; self.photos=[]
        tk.Label(root,text='QPSK IMAGE TRANSMISSION LAB',bg='#12243a',fg='white',font=('DejaVu Sans',24,'bold')).pack(anchor='w',padx=28,pady=(22,4))
        tk.Label(root,text='Hamming (7,4)  /  AWGN  /  BER + PSNR',bg='#12243a',fg='#a5ced1',font=('DejaVu Sans',15)).pack(anchor='w',padx=28)
        controls=tk.Frame(root,bg='#eaf4f5'); controls.pack(fill='x',padx=28,pady=18,ipady=12)
        tk.Label(controls,text='Eb/N0 (dB)',font=('DejaVu Sans',13,'bold'),bg='#eaf4f5').pack(side='left',padx=12)
        tk.Scale(controls,from_=-2,to=12,resolution=1,variable=self.db,orient='horizontal',length=210,bg='#eaf4f5',highlightthickness=0).pack(side='left')
        ttk.Combobox(controls,textvariable=self.basis,values=['channel','info'],state='readonly',width=10,font=('DejaVu Sans',13)).pack(side='left',padx=12)
        tk.Button(controls,text='Open image',command=self.open_image,font=('DejaVu Sans',13)).pack(side='left',padx=10)
        tk.Button(controls,text='TRANSMIT',command=self.run,bg='#007f86',fg='white',font=('DejaVu Sans',14,'bold'),padx=12).pack(side='left',padx=10)
        self.note=tk.Label(controls,text='',bg='#eaf4f5',font=('DejaVu Sans',11)); self.note.pack(side='left',padx=5)
        panel=tk.Frame(root,bg='#12243a'); panel.pack(fill='both',expand=True,padx=28)
        self.views=[]; self.labels=[]
        for name in ['ORIGINAL','UNCODED QPSK','HAMMING (7,4)']:
            card=tk.Frame(panel,bg='white'); card.pack(side='left',expand=True,fill='both',padx=7,pady=5)
            tk.Label(card,text=name,bg='white',fg='#12243a',font=('DejaVu Sans',15,'bold')).pack(pady=(16,10))
            view=tk.Label(card,bg='white'); view.pack(); self.views.append(view)
            lab=tk.Label(card,text='',bg='white',fg='#12243a',font=('DejaVu Sans',13),justify='center'); lab.pack(pady=14); self.labels.append(lab)
        self.status=tk.Label(root,text='',bg='#12243a',fg='#a5ced1',font=('DejaVu Sans',13),anchor='w'); self.status.pack(fill='x',padx=30,pady=14)
        self.run()
    def open_image(self):
        filename=filedialog.askopenfilename(filetypes=[('Image','*.bmp *.png *.jpg *.jpeg'),('All files','*')])
        if filename: self.path=Path(filename); self.run()
    def run(self):
        try:
            a=read_image(self.path)
            if a.size>1024*1024: raise ValueError('Choose an image smaller than 1 megapixel for the demo.')
            self.seed+=1; db=self.db.get(); basis=self.basis.get(); arrays=[a]; messages=[f'{a.shape[1]} x {a.shape[0]} pixels\n{a.size*8:,} information bits']
            for coded in (False,True):
                out,e,_,flag,_=restore(a,db,coded,basis,self.seed); arrays.append(out); messages.append(f'BER: {e:.4%}\nPSNR: {psnr(a,out):.2f} dB\n'+(f'Syndrome flags: {flag:,}' if coded else 'Code rate: 1'))
            self.photos=[]
            for arr,view,label,msg in zip(arrays,self.views,self.labels,messages):
                im=Image.fromarray(arr); ratio=280/max(im.size); im=im.resize(tuple(max(1,int(v*ratio)) for v in im.size),Image.Resampling.NEAREST); photo=ImageTk.PhotoImage(im); self.photos.append(photo); view.config(image=photo); label.config(text=msg)
            self.note.config(text='same transmitted-bit energy' if basis=='channel' else 'same information-bit energy'); self.status.config(text=f'Completed | {db:g} dB | seed {self.seed} | Hamming overhead +75% | simulation only')
        except Exception as e: messagebox.showerror('Transmission error',str(e))

def main():
    p=argparse.ArgumentParser(); p.add_argument('--record-demo',action='store_true'); args=p.parse_args()
    if not SAMPLE.exists(): generate_sample()
    root=tk.Tk(); app=Lab(root)
    if args.record_demo:
        def change(db,basis): app.db.set(db); app.basis.set(basis); app.run()
        for t,db,basis in [(6000,0,'channel'),(14000,4,'channel'),(22000,4,'info'),(29000,8,'info')]:
            root.after(t,lambda db=db,basis=basis:change(db,basis))
        root.after(39000,root.destroy)
    root.mainloop()
if __name__=='__main__': main()
