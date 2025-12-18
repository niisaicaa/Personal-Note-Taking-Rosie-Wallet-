import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkcalendar import DateEntry
from datetime import datetime
import json
import os
import re
from PIL import Image, ImageTk, UnidentifiedImageError

DATA_FILE = "data_pengeluaran_income_expense.json"

def format_ribuan(angka):
    try:
        angka_int = int(angka)
        return f"{angka_int:,}".replace(",", ".")
    except:
        return angka

def bersihkan_ribuan(angka_str):
    return int(re.sub(r"[^\d]", "", angka_str))

class Node:
    def __init__(self, tanggal, nama, jumlah, tipe):
        self.tanggal = tanggal
        self.nama = nama
        self.jumlah = jumlah
        self.tipe = tipe
        self.prev = None
        self.next = None

class PengeluaranList:
    def __init__(self):
        self.head = None

    def tambah(self, tanggal, nama, jumlah, tipe):
        new_node = Node(tanggal, nama, jumlah, tipe)
        if not self.head:
            self.head = new_node
        else:
            temp = self.head
            while temp.next:
                temp = temp.next
            temp.next = new_node
            new_node.prev = temp

    def hapus_spesifik(self, tanggal, nama, jumlah, tipe):
        temp = self.head
        while temp:
            if temp.tanggal == tanggal and temp.nama == nama and temp.jumlah == jumlah and temp.tipe == tipe:
                if temp.prev:
                    temp.prev.next = temp.next
                else:
                    self.head = temp.next
                if temp.next:
                    temp.next.prev = temp.prev
                return True
            temp = temp.next
        return False

    def cari(self, keyword):
        hasil = []
        temp = self.head
        while temp:
            if keyword.lower() in temp.nama.lower():
                hasil.append(temp)
            temp = temp.next
        return hasil

    def sortir_jumlah(self, descending=False):
        if not self.head:
            return
        swapped = True
        start_node = self.head
        while swapped:
            swapped = False
            current = start_node
            while current and current.next:
                if (descending and current.jumlah < current.next.jumlah) or \
                   (not descending and current.jumlah > current.next.jumlah):
                    current.tanggal, current.next.tanggal = current.next.tanggal, current.tanggal
                    current.nama, current.next.nama = current.next.nama, current.nama
                    current.jumlah, current.next.jumlah = current.next.jumlah, current.jumlah
                    current.tipe, current.next.tipe = current.next.tipe, current.tipe
                    swapped = True
                current = current.next
            if not swapped:
                break

    def sortir_nama(self, descending=False):
        if not self.head:
            return
        swapped = True
        start_node = self.head
        while swapped:
            swapped = False
            current = start_node
            while current and current.next:
                if (descending and current.nama.lower() < current.next.nama.lower()) or \
                   (not descending and current.nama.lower() > current.next.nama.lower()):
                    current.tanggal, current.next.tanggal = current.next.tanggal, current.tanggal
                    current.nama, current.next.nama = current.next.nama, current.nama
                    current.jumlah, current.next.jumlah = current.next.jumlah, current.jumlah
                    current.tipe, current.next.tipe = current.next.tipe, current.tipe
                    swapped = True
                current = current.next
            if not swapped:
                break

    def sortir_tanggal(self, descending=False):
        if not self.head:
            return
        swapped = True
        start_node = self.head
        while swapped:
            swapped = False
            current = start_node
            while current and current.next:
                if (descending and current.tanggal < current.next.tanggal) or \
                   (not descending and current.tanggal > current.next.tanggal):
                    current.tanggal, current.next.tanggal = current.next.tanggal, current.tanggal
                    current.nama, current.next.nama = current.next.nama, current.nama
                    current.jumlah, current.next.jumlah = current.next.jumlah, current.jumlah
                    current.tipe, current.next.tipe = current.next.tipe, current.tipe
                    swapped = True
                current = current.next
            if not swapped:
                break

    def filter_tanggal(self, dari, sampai):
        hasil = []
        temp = self.head
        while temp:
            if dari <= temp.tanggal <= sampai:
                hasil.append(temp)
            temp = temp.next
        return hasil

    def semua(self):
        temp = self.head
        hasil = []
        while temp:
            hasil.append(temp)
            temp = temp.next
        return hasil

    def clear(self):
        self.head = None

    def load_from_list(self, list_data):
        self.clear()
        for item in list_data:
            self.tambah(item['tanggal'], item['nama'], item['jumlah'], item.get('tipe', 'Pengeluaran'))

    def to_list(self):
        result = []
        temp = self.head
        while temp:
            result.append({
                'tanggal': temp.tanggal,
                'nama': temp.nama,
                'jumlah': temp.jumlah,
                'tipe': temp.tipe
            })
            temp = temp.next
        return result

class LaporanKeuangan:
    def __init__(self, root, data_list):
        self.root = root
        self.data_list = data_list
        self.root.title("Laporan Keuangan (Rentang Terpilih)")
        self.root.geometry("400x300")

        self.label_pemasukan = tk.Label(root, text="Total Pemasukan: 0", font=("Arial", 12, "bold"))
        self.label_pemasukan.pack(pady=10)

        self.label_pengeluaran = tk.Label(root, text="Total Pengeluaran: 0", font=("Arial", 12, "bold"))
        self.label_pengeluaran.pack(pady=10)

        self.label_persentase_header = tk.Label(root, text="Persentase Pemasukan dan Pengeluaran", font=("Arial", 12, "bold"))
        self.label_persentase_header.pack(pady=(10,0))

        self.label_persentase_pemasukan = tk.Label(root, text="Persentase Pemasukan: 0%", font=("Arial", 12))
        self.label_persentase_pemasukan.pack(pady=5)

        self.label_persentase_pengeluaran = tk.Label(root, text="Persentase Pengeluaran: 0%", font=("Arial", 12))
        self.label_persentase_pengeluaran.pack(pady=5)

        self.tampilkan_laporan()

    def tampilkan_laporan(self):
        total_pemasukan = 0
        total_pengeluaran = 0
        
        for item in self.data_list:
            if item['tipe'] == "Pemasukan":
                total_pemasukan += item['jumlah']
            else:
                total_pengeluaran += item['jumlah']

        self.label_pemasukan.config(text=f"Total Pemasukan: {format_ribuan(total_pemasukan)}")
        self.label_pengeluaran.config(text=f"Total Pengeluaran: {format_ribuan(total_pengeluaran)}")

        total_keseluruhan = total_pemasukan + total_pengeluaran
        if total_keseluruhan > 0:
            persentase_pemasukan = (total_pemasukan / total_keseluruhan) * 100
            persentase_pengeluaran = (total_pengeluaran / total_keseluruhan) * 100
        else:
            persentase_pemasukan = 0
            persentase_pengeluaran = 0

        self.label_persentase_pemasukan.config(text=f"Persentase Pemasukan: {persentase_pemasukan:.2f}%")
        self.label_persentase_pengeluaran.config(text=f"Persentase Pengeluaran: {persentase_pengeluaran:.2f}%")

class Aplikasi:
    def __init__(self, root):
        self.data = PengeluaranList()
        self.root = root
        self.root.title("Rossie Wallet")
        self.selected_item = None
        self.logo_image = None

        self.sort_column = None
        self.sort_ascending = True

        top_frame = ttk.Frame(root)
        top_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=5, pady=5)

        input_fields_frame = ttk.Frame(top_frame)
        input_fields_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,10))

        tk.Label(input_fields_frame, text="Tanggal:").grid(row=0, column=0, padx=5, pady=3, sticky="w")
        self.ent_tanggal = DateEntry(input_fields_frame, date_pattern="yyyy-mm-dd", width=17)
        self.ent_tanggal.grid(row=0, column=1, padx=5, pady=3, sticky="ew")

        tk.Label(input_fields_frame, text="Nama:").grid(row=1, column=0, padx=5, pady=3, sticky="w")
        self.ent_nama = tk.Entry(input_fields_frame, width=20)
        self.ent_nama.grid(row=1, column=1, padx=5, pady=3, sticky="ew")

        tk.Label(input_fields_frame, text="Jumlah:").grid(row=2, column=0, padx=5, pady=3, sticky="w")
        self.ent_jumlah = tk.Entry(input_fields_frame, width=20)
        self.ent_jumlah.grid(row=2, column=1, padx=5, pady=3, sticky="ew")
        self.ent_jumlah.bind("<KeyRelease>", self.format_jumlah_input)

        tk.Label(input_fields_frame, text="Tipe:").grid(row=3, column=0, padx=5, pady=3, sticky="w")
        self.ent_tipe = tk.StringVar(value="Pengeluaran")

        tipe_radio_frame = ttk.Frame(input_fields_frame)
        tipe_radio_frame.grid(row=3, column=1, padx=5, pady=3, sticky="ew")
        tk.Radiobutton(tipe_radio_frame, text="Pengeluaran", variable=self.ent_tipe, value="Pengeluaran").pack(side=tk.LEFT, expand=True)
        tk.Radiobutton(tipe_radio_frame, text="Pemasukan", variable=self.ent_tipe, value="Pemasukan").pack(side=tk.LEFT, expand=True)

        input_fields_frame.columnconfigure(1, weight=1)

        button_frame = ttk.Frame(root)
        button_frame.grid(row=1, column=0, columnspan=3, pady=5, sticky="ew")

        spacer_left = ttk.Frame(button_frame)
        spacer_left.pack(side=tk.LEFT, expand=True)

        tk.Button(button_frame, text="Tambah", command=self.tambah).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Update", command=self.update).pack(side=tk.LEFT, padx=5)

        spacer_right = ttk.Frame(button_frame)
        spacer_right.pack(side=tk.LEFT, expand=True)

        search_filter_frame = ttk.LabelFrame(root, text="Pencarian dan Filter")
        search_filter_frame.grid(row=2, column=0, columnspan=3, padx=5, pady=5, sticky="ew")

        tk.Label(search_filter_frame, text="Cari Nama:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.ent_cari = tk.Entry(search_filter_frame)
        self.ent_cari.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        tk.Button(search_filter_frame, text="Cari", command=self.cari).grid(row=0, column=2, padx=5, pady=2)

        tk.Label(search_filter_frame, text="Filter Tipe:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.filter_tipe = tk.StringVar(value="Semua")
        tk.OptionMenu(search_filter_frame, self.filter_tipe, "Semua", "Pemasukan", "Pengeluaran", command=self.filter_tipe_changed).grid(row=1, column=1, columnspan=2, padx=5, pady=2, sticky="ew")

        tk.Label(search_filter_frame, text="Dari Tanggal:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.ent_dari = DateEntry(search_filter_frame, date_pattern="yyyy-mm-dd", width=12)
        self.ent_dari.grid(row=2, column=1, padx=5, pady=2, sticky="ew")

        tk.Label(search_filter_frame, text="Sampai Tanggal:").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.ent_sampai = DateEntry(search_filter_frame, date_pattern="yyyy-mm-dd", width=12)
        self.ent_sampai.grid(row=3, column=1, padx=5, pady=2, sticky="ew")
        tk.Button(search_filter_frame, text="Terapkan Filter Tanggal", command=self.filter_tanggal).grid(row=2, column=2, rowspan=2, padx=5, pady=2, sticky="ns")

        search_filter_frame.columnconfigure(1, weight=1)

        self.tree_columns = {"Tanggal": "Tanggal", "Nama": "Nama", "Jumlah": "Jumlah", "Tipe": "Tipe"}
        self.tree = ttk.Treeview(root, columns=list(self.tree_columns.keys()), show='headings')

        for col_id, col_text in self.tree_columns.items():
            self.tree.heading(col_id, text=f"{col_text} -", anchor="w", command=lambda c=col_id: self.toggle_sort(c))

        self.tree.column("Tanggal", width=100, minwidth=80, stretch=tk.NO)
        self.tree.column("Nama", width=150, minwidth=100)
        self.tree.column("Jumlah", width=120, minwidth=100, anchor="e", stretch=tk.NO)
        self.tree.column("Tipe", width=100, minwidth=80, stretch=tk.NO)

        self.tree.grid(row=3, column=0, columnspan=2, padx=(5,0), pady=5, sticky="nsew")

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=3, column=2, sticky="ns", pady=5, padx=(0,5))

        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        bottom_frame = ttk.Frame(root)
        bottom_frame.grid(row=4, column=0, columnspan=3, pady=5, sticky="ew")

        tk.Button(bottom_frame, text="Hapus", command=self.hapus_terpilih).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Laporan Keuangan", command=self.buka_laporan_keuangan).pack(side=tk.RIGHT, padx=5)

        self.label_saldo = tk.Label(root, text="Saldo Tampilan: 0", font=("Arial", 14, "bold"))
        self.label_saldo.grid(row=5, column=0, columnspan=3, pady=10)

        self.load_data()
        self.update_header_texts()

    def update_header_texts(self):
        for col_id, col_text in self.tree_columns.items():
            header_text = f"{col_text}"
            sortable_columns = ["Tanggal", "Nama", "Jumlah"]
            if col_id in sortable_columns:
                if self.sort_column == col_id:
                    indicator = " ▲" if self.sort_ascending else " ▼"
                    header_text += indicator
                else:
                    header_text += " -"
            self.tree.heading(col_id, text=header_text, anchor="w")

    def toggle_sort(self, column_id):
        sortable_columns = ["Tanggal", "Nama", "Jumlah"]
        if column_id not in sortable_columns:
            return

        if self.sort_column == column_id:
            if self.sort_ascending:
                self.sort_ascending = False
            else:
                self.sort_column = None
                current_view_data = self.data.to_list()
                try:
                    if os.path.exists(DATA_FILE):
                        with open(DATA_FILE, "r") as f:
                            list_data_from_file = json.load(f)
                        self.data.load_from_list(list_data_from_file)
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal memuat data untuk reset urutan: {e}")
                    self.data.load_from_list(current_view_data)
        else:
            self.sort_column = column_id
            self.sort_ascending = True

        if self.sort_column:
            if self.sort_column == "Tanggal":
                self.data.sortir_tanggal(descending=(not self.sort_ascending))
            elif self.sort_column == "Nama":
                self.data.sortir_nama(descending=(not self.sort_ascending))
            elif self.sort_column == "Jumlah":
                self.data.sortir_jumlah(descending=(not self.sort_ascending))

        self.update_header_texts()
        self.tampilkan_filtered()

    def format_jumlah_input(self, event):
        current_text = self.ent_jumlah.get()
        pos = self.ent_jumlah.index(tk.INSERT)
        cleaned = re.sub(r"[^\d]", "", current_text)

        if not cleaned:
            return

        try:
            num = int(cleaned)
            formatted = format_ribuan(num)
            
            cursor_offset_from_end = len(current_text) - pos
            
            self.ent_jumlah.delete(0, tk.END)
            self.ent_jumlah.insert(0, formatted)

            new_pos = len(formatted) - cursor_offset_from_end
            
            current_dots = current_text.count('.')
            formatted_dots = formatted.count('.')
            dot_diff = formatted_dots - current_dots
            
            original_digits_before_cursor = len(re.sub(r"[^\d]", "", current_text[:pos]))
            current_pos_in_formatted = 0
            digits_counted = 0
            for char_idx, char_val in enumerate(formatted):
                if char_val.isdigit():
                    digits_counted += 1
                if digits_counted == original_digits_before_cursor:
                    current_pos_in_formatted = char_idx + 1
                    
                    if char_idx + 1 < len(formatted) and formatted[char_idx+1] == '.' and current_text[pos-1].isdigit():
                         pass
                    break
                if char_idx == len(formatted) -1:
                    current_pos_in_formatted = len(formatted)

            self.ent_jumlah.icursor(max(0, current_pos_in_formatted if original_digits_before_cursor > 0 else new_pos ))

        except ValueError:
            pass

    def tambah(self):
        try:
            tanggal = self.ent_tanggal.get_date().strftime("%Y-%m-%d")
            nama = self.ent_nama.get()
            if not nama.strip():
                messagebox.showerror("Error", "Nama tidak boleh kosong")
                return
            jumlah_str = self.ent_jumlah.get()
            if not jumlah_str.strip():
                messagebox.showerror("Error", "Jumlah tidak boleh kosong")
                return
            jumlah = bersihkan_ribuan(jumlah_str)
            tipe = self.ent_tipe.get()

            self.data.tambah(tanggal, nama, jumlah, tipe)
            
            if self.sort_column:
                sort_method = getattr(self.data, f"sortir_{self.sort_column.lower()}", None)
                if sort_method:
                    sort_method(descending=(not self.sort_ascending))

            self.save_data()
            self.tampilkan_filtered()
            self.ent_nama.delete(0, tk.END)
            self.ent_jumlah.delete(0, tk.END)
            self.ent_tanggal.set_date(datetime.now())
        except ValueError as e:
            messagebox.showerror("Error", f"Format jumlah salah: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")

    def cari(self):
        keyword = self.ent_cari.get()

        data_awal = self.data.semua()
        
        tipe_filter = self.filter_tipe.get()
        if tipe_filter != "Semua":
            data_setelah_tipe = [d for d in data_awal if d.tipe == tipe_filter]
        else:
            data_setelah_tipe = data_awal
        
        if not keyword.strip():
            self.tampilkan(data_setelah_tipe)
            return

        hasil_cari_objek = []
        for node in data_setelah_tipe:
            if keyword.lower() in node.nama.lower():
                hasil_cari_objek.append(node)
        
        self.tampilkan(hasil_cari_objek)

    def hapus_terpilih(self):
        selected_items_ids = self.tree.selection()
        if not selected_items_ids:
            messagebox.showwarning("Peringatan", "Pilih satu atau lebih baris untuk dihapus")
            return

        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin menghapus data yang dipilih?"):
            items_to_remove_from_tree = []
            for item_id in selected_items_ids:
                values = self.tree.item(item_id, 'values')
                try:
                    tanggal, nama, jumlah_str, tipe = values[0], values[1], values[2], values[3]
                    jumlah = bersihkan_ribuan(jumlah_str)
                    berhasil = self.data.hapus_spesifik(tanggal, nama, jumlah, tipe)
                    if berhasil:
                        items_to_remove_from_tree.append(item_id)
                    else:
                        messagebox.showwarning("Gagal Hapus Sebagian", f"Data {nama} tidak ditemukan di list internal.")
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal memproses penghapusan untuk {values[1]}: {e}")
            
            for item_id in items_to_remove_from_tree:
                if self.tree.exists(item_id):
                    self.tree.delete(item_id)

            if items_to_remove_from_tree:
                self.save_data()
                self.update_saldo()
            
            if not self.tree.selection():
                 self.ent_nama.delete(0, tk.END)
                 self.ent_jumlah.delete(0, tk.END)
                 self.ent_tanggal.set_date(datetime.now())
                 self.selected_item = None

    def filter_tanggal(self):
        try:
            dari_str = self.ent_dari.get_date().strftime("%Y-%m-%d")
            sampai_str = self.ent_sampai.get_date().strftime("%Y-%m-%d")
            
            if dari_str > sampai_str:
                messagebox.showerror("Error", "Tanggal 'Dari' tidak boleh lebih besar dari tanggal 'Sampai'")
                return

            semua_data_objek = self.data.semua()
            
            tipe_filter = self.filter_tipe.get()
            if tipe_filter != "Semua":
                data_setelah_filter_tipe = [d for d in semua_data_objek if d.tipe == tipe_filter]
            else:
                data_setelah_filter_tipe = semua_data_objek
            
            hasil_filter_final_objek = []
            for node in data_setelah_filter_tipe:
                if dari_str <= node.tanggal <= sampai_str:
                    hasil_filter_final_objek.append(node)
            
            self.tampilkan(hasil_filter_final_objek)
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan saat filter tanggal: {e}")

    def filter_tipe_changed(self, event=None):
        self.filter_tanggal()

    def tampilkan(self, data_objek_list):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for d_node in data_objek_list:
            tag = "pemasukan" if d_node.tipe == "Pemasukan" else "pengeluaran"
            self.tree.insert("", "end", values=(d_node.tanggal, d_node.nama, format_ribuan(d_node.jumlah), d_node.tipe), tags=(tag,))
        self.tree.tag_configure("pemasukan", foreground="green")
        self.tree.tag_configure("pengeluaran", foreground="red")
        self.update_saldo()

    def tampilkan_filtered(self, data_objek_list=None):
        self.filter_tanggal()

    def update_saldo(self):
        total = 0
        for item_id in self.tree.get_children():
            values = self.tree.item(item_id, 'values')
            if not values:
                continue
            
            jumlah_str = values[2]
            tipe = values[3]
            
            jumlah = bersihkan_ribuan(jumlah_str)
            
            if tipe == "Pemasukan":
                total += jumlah
            else:
                total -= jumlah
        
        self.label_saldo.config(text=f"Total Saldo: {format_ribuan(total)}")
        if total < 0:
            self.label_saldo.config(fg="red")
        else:
            self.label_saldo.config(fg="green")

    def save_data(self):
        list_data = self.data.to_list()
        try:
            with open(DATA_FILE, "w") as f:
                json.dump(list_data, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan data:\n{e}")

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    list_data = json.load(f)
                self.data.load_from_list(list_data)
            except Exception as e:
                messagebox.showerror("Error", f"Gagal memuat data:\n{e}")
                self.data.clear()
        else:
            self.data.clear()

        self.sort_column = None
        self.update_header_texts()
        
        semua_data_objek = self.data.semua()

        if semua_data_objek:
            try:
                min_date_str = min(d.tanggal for d in semua_data_objek)
                max_date_str = max(d.tanggal for d in semua_data_objek)
                
                min_date_obj = datetime.strptime(min_date_str, "%Y-%m-%d")
                max_date_obj = datetime.strptime(max_date_str, "%Y-%m-%d")

                self.ent_dari.set_date(min_date_obj)
                self.ent_sampai.set_date(max_date_obj)
            except ValueError:
                pass
                
        self.tampilkan(semua_data_objek)

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            self.selected_item = selected[0]
            values = self.tree.item(selected[0], 'values')
            if not values:
                self.selected_item = None
                return

            tanggal_str, nama, jumlah_str, tipe = values[0], values[1], values[2], values[3]
            try:
                date_obj = datetime.strptime(tanggal_str, "%Y-%m-%d")
                self.ent_tanggal.set_date(date_obj)
            except ValueError:
                self.ent_tanggal.set_date(datetime.now())
                
            self.ent_nama.delete(0, tk.END)
            self.ent_nama.insert(0, nama)
            self.ent_jumlah.delete(0, tk.END)
            self.ent_jumlah.insert(0, jumlah_str)
            self.ent_tipe.set(tipe)
        else:
            self.selected_item = None
            self.ent_nama.delete(0, tk.END)
            self.ent_jumlah.delete(0, tk.END)
            self.ent_tanggal.set_date(datetime.now())

    def update(self):
        if not self.selected_item:
            messagebox.showwarning("Peringatan", "Pilih data yang ingin diupdate terlebih dahulu")
            return

        try:
            tanggal_baru_dt = self.ent_tanggal.get_date()
            tanggal_baru = tanggal_baru_dt.strftime("%Y-%m-%d")

            nama_baru = self.ent_nama.get()
            if not nama_baru.strip():
                messagebox.showerror("Error", "Nama tidak boleh kosong")
                return
            jumlah_str_baru = self.ent_jumlah.get()
            if not jumlah_str_baru.strip():
                messagebox.showerror("Error", "Jumlah tidak boleh kosong")
                return

            jumlah_baru = bersihkan_ribuan(jumlah_str_baru)
            tipe_baru = self.ent_tipe.get()

            values_lama = self.tree.item(self.selected_item, 'values')
            tanggal_lama, nama_lama, jumlah_str_lama, tipe_lama = values_lama[0], values_lama[1], values_lama[2], values_lama[3]
            jumlah_lama = bersihkan_ribuan(jumlah_str_lama)

            berhasil_hapus = self.data.hapus_spesifik(tanggal_lama, nama_lama, jumlah_lama, tipe_lama)
            if not berhasil_hapus:
                messagebox.showerror("Error", "Data lama tidak ditemukan di list internal untuk diupdate.")
                return

            self.data.tambah(tanggal_baru, nama_baru, jumlah_baru, tipe_baru)

            if self.sort_column:
                sort_method = getattr(self.data, f"sortir_{self.sort_column.lower()}", None)
                if sort_method:
                    sort_method(descending=(not self.sort_ascending))
            
            self.save_data()
            self.tampilkan_filtered()
            messagebox.showinfo("Sukses", "Data berhasil diupdate")

        except ValueError:
            messagebox.showerror("Error", "Format jumlah salah saat update")
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan saat update: {e}")

        self.ent_nama.delete(0, tk.END)
        self.ent_jumlah.delete(0, tk.END)
        self.ent_tanggal.set_date(datetime.now())
        if self.selected_item and self.tree.exists(self.selected_item):
            self.tree.selection_remove(self.selected_item)
        self.selected_item = None

    def buka_laporan_keuangan(self):
        displayed_data = []
        for item_id in self.tree.get_children():
            values = self.tree.item(item_id, 'values')
            if not values:
                continue
            
            tanggal, nama, jumlah_str, tipe = values

            jumlah = bersihkan_ribuan(jumlah_str)
            
            displayed_data.append({
                'tanggal': tanggal,
                'nama': nama,
                'jumlah': jumlah,
                'tipe': tipe
            })
            
        laporan_window = tk.Toplevel(self.root)
        LaporanKeuangan(laporan_window, displayed_data)

if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style()
    icon = tk.PhotoImage(file="icon.png")
    root.iconphoto(True, icon)
    available_themes = style.theme_names()
    if 'clam' in available_themes:
        style.theme_use('clam')
    elif 'vista' in available_themes:
         style.theme_use('vista')
    elif 'xpnative' in available_themes:
        style.theme_use('xpnative')
    else:
        style.theme_use(available_themes[0] if available_themes else 'default')

    style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
    style.configure("TRadiobutton", font=("Segoe UI", 9))
    style.configure("TButton", font=("Segoe UI", 9))
    style.configure("TLabel", font=("Segoe UI", 9))
    style.configure("TEntry", font=("Segoe UI", 9))
    
    app = Aplikasi(root)
    root.mainloop()