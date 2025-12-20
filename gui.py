from sys import exit
from threading import Thread
from tkinter import ttk, Tk, StringVar, Text, VERTICAL
import queue

from utils.logger import Logger
from utils.daytypes import Workday
from scraper import scrape_from_wfm, copy_to_myhr

class WfmToMyhrGui:
    root: Tk

    wfm_username: StringVar
    wfm_password: StringVar

    myhr_username: StringVar
    myhr_password: StringVar

    logger: Logger = Logger()

    def __init__(self, root: Tk):
        self.root = root
        self.root.title('Student WFM data transfer tool')

        # MAIN FRAME
        mainframe = ttk.Frame(root, padding=(3, 3, 12, 12))
        mainframe.grid(row=0, column=0, rowspan=1, columnspan=3)

        # LEFT SIDE
        paned_window = ttk.Panedwindow(mainframe, orient=VERTICAL)
        paned_window.grid(row=0, column=0)

        wfm_lblframe = ttk.Labelframe(paned_window, text='WFM login')

        self.wfm_username = StringVar()
        self.wfm_password = StringVar()

        wfm_username_lbl = ttk.Label(wfm_lblframe, text='Username:')
        wfm_username_entry = ttk.Entry(wfm_lblframe, textvariable=self.wfm_username)
        wfm_password_lbl = ttk.Label(wfm_lblframe, text='Password:')
        wfm_password_entry = ttk.Entry(wfm_lblframe, textvariable=self.wfm_password, show='*')

        wfm_lblframe.grid(row=0, column=0, rowspan=2, columnspan=2)
        wfm_username_lbl.grid(row=0, column=0)
        wfm_username_entry.grid(row=0, column=1)
        wfm_password_lbl.grid(row=1, column=0)
        wfm_password_entry.grid(row=1, column=1)

        for child in wfm_lblframe.winfo_children(): 
            child.grid_configure(padx=5, pady=5)

        myhr_lblframe = ttk.Labelframe(paned_window, text='MyHR login')

        self.myhr_username = StringVar()
        self.myhr_password = StringVar()

        myhr_username_lbl = ttk.Label(myhr_lblframe, text='Username:')
        myhr_username_entry = ttk.Entry(myhr_lblframe, textvariable=self.myhr_username)
        myhr_password_lbl = ttk.Label(myhr_lblframe, text='Password:')
        myhr_password_entry = ttk.Entry(myhr_lblframe, textvariable=self.myhr_password, show='*')

        myhr_lblframe.grid(row=0, column=0, rowspan=2, columnspan=2)
        myhr_username_lbl.grid(row=0, column=0)
        myhr_username_entry.grid(row=0, column=1)
        myhr_password_lbl.grid(row=1, column=0)
        myhr_password_entry.grid(row=1, column=1)

        for child in myhr_lblframe.winfo_children(): 
            child.grid_configure(padx=5, pady=5)

        start_btn = ttk.Button(paned_window, text='Start', command=self.__start_scraping)
        clear_btn = ttk.Button(paned_window, text='Clear logs', command=self.logger.clear)
        exit_btn = ttk.Button(paned_window, text='Exit', command=exit)

        paned_window.add(wfm_lblframe) # type: ignore
        paned_window.add(myhr_lblframe) # type: ignore
        paned_window.add(start_btn) # type: ignore
        paned_window.add(clear_btn) # type: ignore
        paned_window.add(exit_btn) # type: ignore

        # RIGHT SIDE
        logs_text = Text(mainframe, height=16, width=60)
        self.logger.set_text(logs_text)
        self.logger.clear()
        logs_text.grid(row=0, column=1)

        scrollbar = ttk.Scrollbar(mainframe, orient=VERTICAL, command=logs_text.yview) # type: ignore
        scrollbar.grid(row=0, column=2, sticky='ns')
        logs_text['yscrollcommand'] = scrollbar.set

        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)	
        mainframe.columnconfigure(2, weight=1)
        for child in mainframe.winfo_children()[:-2]: 
            child.grid_configure(padx=5, pady=5)

    def __start_scraping(self):
        return_queue: queue.SimpleQueue[Workday] = queue.SimpleQueue()

        scraping_thread = Thread(target=scrape_from_wfm, args=[self.wfm_username.get(), self.wfm_password.get(), self.logger, return_queue], daemon=True)
        scraping_thread.start()

        self.root.after(500, self.__check_scraping, return_queue, scraping_thread)

    def __check_scraping(self, return_queue: queue.SimpleQueue[Workday], scraping_thread: Thread):
        if scraping_thread.is_alive():
            self.root.after(500, self.__check_scraping, return_queue, scraping_thread)
            return
        
        if return_queue.empty():
            self.logger.log("Scraping failed, aborting transfer.")
            return
        
        self.logger.log('Scraping successful, moving on to copying.')
        self.__start_copying(return_queue)

    def __start_copying(self, data_queue: queue.SimpleQueue[Workday]):

        copying_thread = Thread(target=copy_to_myhr, args=[self.myhr_username.get(), self.myhr_password.get(), self.logger, data_queue], daemon=True)
        copying_thread.start()

        self.root.after(500, self.__check_copying, copying_thread)

    def __check_copying(self, scraping_thread: Thread):
        if scraping_thread.is_alive():
            self.root.after(500, self.__check_copying, scraping_thread)
            return
        
        self.logger.log('Copying successful.')
        self.logger.log('Don\'t forget to hand in your schedule on time!')

    

