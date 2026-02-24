"""
ANTIVIRUS PENAWAR - UNTUK TUJUAN EDUKASI
Mata Kuliah: Keamanan Sistem
Penawar untuk Ransomware Simulator
"""

import os
from cryptography.fernet import Fernet
import datetime
import shutil

class AntivirusPenawar:
    def __init__(self):
        self.key_file = "key_penawar.key"
        self.key = None
        self.quarantine_folder = "karantina"
        self.log_file = "scan_log.txt"
        
    def load_key(self):
        """Memuat kunci enkripsi dari file"""
        try:
            with open(self.key_file, 'rb') as key_file:
                self.key = key_file.read()
            print(f"[✓] Kunci berhasil dimuat dari {self.key_file}")
            return True
        except FileNotFoundError:
            print(f"[-] File kunci {self.key_file} tidak ditemukan!")
            return False
    
    def scan_for_infected(self, path='.'):
        """Memindai file yang terinfeksi (berakhiran .encrypted)"""
        infected_files = []
        
        for root, dirs, files in os.walk(path):
            # Hindari folder karantina
            if self.quarantine_folder in root:
                continue
                
            for file in files:
                if file.endswith('.encrypted'):
                    file_path = os.path.join(root, file)
                    infected_files.append(file_path)
        
        return infected_files
    
    def heuristic_scan(self, path='.'):
        """Pemindaian heuristik - mendeteksi perilaku mencurigakan"""
        suspicious_files = []
        
        for root, dirs, files in os.walk(path):
            for file in files:
                file_path = os.path.join(root, file)
                
                # Cek file yang berubah ekstensi secara mencurigakan
                if '.encrypted' in file:
                    suspicious_files.append(file_path)
                    continue
                
                # Cek ukuran file (file hasil enkripsi biasanya lebih besar)
                try:
                    size = os.path.getsize(file_path)
                    if size > 1000000:  # 1MB, bisa disesuaikan
                        # File besar patut dicurigai, tapi tidak otomatis virus
                        pass
                except:
                    pass
        
        return suspicious_files
    
    def decrypt_file(self, encrypted_path, cipher):
        """Mendekripsi file yang terinfeksi"""
        try:
            # Baca file terenkripsi
            with open(encrypted_path, 'rb') as file:
                encrypted_data = file.read()
            
            # Dekripsi
            decrypted_data = cipher.decrypt(encrypted_data)
            
            # Tentukan nama file asli (hapus .encrypted)
            original_path = encrypted_path.replace('.encrypted', '')
            
            # Simpan file asli
            with open(original_path, 'wb') as file:
                file.write(decrypted_data)
            
            # Hapus file terenkripsi
            os.remove(encrypted_path)
            
            return True
        except Exception as e:
            print(f"[-] Gagal dekripsi {encrypted_path}: {e}")
            return False
    
    def quarantine_file(self, file_path):
        """Memindahkan file mencurigakan ke karantina"""
        if not os.path.exists(self.quarantine_folder):
            os.makedirs(self.quarantine_folder)
        
        try:
            file_name = os.path.basename(file_path)
            quarantine_path = os.path.join(self.quarantine_folder, file_name)
            
            shutil.move(file_path, quarantine_path)
            print(f"[!] File dikarantina: {file_name}")
            
            # Catat ke log
            self.write_log(f"QUARANTINE: {file_name} dipindahkan ke karantina")
            
            return True
        except Exception as e:
            print(f"[-] Gagal karantina {file_path}: {e}")
            return False
    
    def restore_from_quarantine(self, file_name):
        """Mengembalikan file dari karantina"""
        quarantine_path = os.path.join(self.quarantine_folder, file_name)
        if os.path.exists(quarantine_path):
            shutil.move(quarantine_path, file_name)
            print(f"[✓] File dikembalikan: {file_name}")
            return True
        return False
    
    def write_log(self, message):
        """Menulis log aktivitas"""
        with open(self.log_file, 'a', encoding='utf-8') as log:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log.write(f"[{timestamp}] {message}\n")
    
    def show_report(self, infected_count, decrypted_count, suspicious_count):
        """Menampilkan laporan hasil scan"""
        print("\n" + "="*50)
        print("  LAPORAN HASIL SCAN ANTIVIRUS")
        print("="*50)
        print(f"Total file terinfeksi ditemukan: {infected_count}")
        print(f"File berhasil disembuhkan: {decrypted_count}")
        print(f"File mencurigakan (heuristik): {suspicious_count}")
        print(f"Log disimpan di: {self.log_file}")
        print("="*50)
        
        # Saran keamanan
        print("\n💡 SARAN KEAMANAN:")
        print("1. Selalu backup data penting secara berkala")
        print("2. Jangan buka lampiran email mencurigakan")
        print("3. Update sistem operasi dan antivirus")
        print("4. Gunakan autentikasi 2 faktor")
        print("="*50)
    
    def run_scan_and_heal(self):
        """Menjalankan pemindaian dan penyembuhan"""
        print("\n" + "="*50)
        print("  ANTIVIRUS PENAWAR - MODE PENYEMBUHAN")
        print("="*50)
        
        # 1. Load kunci
        if not self.load_key():
            print("[!] Mencari kunci di folder lain...")
            # Coba cari file kunci di direktori lain
            for root, dirs, files in os.walk('.'):
                if self.key_file in files:
                    self.key_file = os.path.join(root, self.key_file)
                    if self.load_key():
                        break
            else:
                print("[-] Kunci tidak ditemukan! Tidak bisa mendekripsi.")
                return
        
        cipher = Fernet(self.key)
        
        # 2. Scan file terinfeksi
        print("\n[*] Memindai file terinfeksi...")
        infected_files = self.scan_for_infected()
        
        if not infected_files:
            print("[✓] Tidak ada file terinfeksi ditemukan!")
        else:
            print(f"[!] Ditemukan {len(infected_files)} file terinfeksi")
            
            # Tampilkan daftar file
            for i, file in enumerate(infected_files, 1):
                print(f"  {i}. {file}")
            
            # Konfirmasi penyembuhan
            confirm = input("\nLanjutkan penyembuhan? (y/n): ")
            if confirm.lower() == 'y':
                decrypted_count = 0
                for file_path in infected_files:
                    if self.decrypt_file(file_path, cipher):
                        print(f"[✓] Disembuhkan: {file_path}")
                        decrypted_count += 1
                        self.write_log(f"DECRYPT: {file_path} berhasil didekripsi")
                
                print(f"\n[✓] {decrypted_count} dari {len(infected_files)} file berhasil disembuhkan")
            else:
                print("[-] Penyembuhan dibatalkan")
                decrypted_count = 0
        
        # 3. Scan heuristik
        print("\n[*] Melakukan pemindaian heuristik...")
        suspicious = self.heuristic_scan()
        
        if suspicious:
            print(f"[!] Ditemukan {len(suspicious)} file mencurigakan:")
            for file in suspicious[:5]:  # Tampilkan max 5
                print(f"  ? {file}")
            
            # Tawarkan karantina
            confirm = input("\nPindahkan file mencurigakan ke karantina? (y/n): ")
            if confirm.lower() == 'y':
                quarantined = 0
                for file_path in suspicious:
                    if self.quarantine_file(file_path):
                        quarantined += 1
                print(f"[!] {quarantined} file dipindahkan ke karantina")
        else:
            print("[✓] Tidak ada file mencurigakan")
        
        # 4. Tampilkan laporan
        self.show_report(
            infected_count=len(infected_files) if infected_files else 0,
            decrypted_count=decrypted_count if 'decrypted_count' in locals() else 0,
            suspicious_count=len(suspicious) if suspicious else 0
        )
        
        # Hapus catatan ransomware jika ada
        if os.path.exists("README_PENTING.txt"):
            os.remove("README_PENTING.txt")
            print("[✓] Catatan ransomware dihapus")

# Jalankan jika file ini dieksekusi langsung
if __name__ == "__main__":
    print("="*60)
    print("ANTIVIRUS PENAWAR - Tugas Keamanan Sistem")
    print("Program ini akan mendekripsi file yang terinfeksi")
    print("="*60)
    
    antivirus = AntivirusPenawar()
    
    while True:
        print("\n--- MENU ANTIVIRUS ---")
        print("1. Scan dan Sembuhkan File Terinfeksi")
        print("2. Lihat Isi Karantina")
        print("3. Pulihkan File dari Karantina")
        print("4. Keluar")
        
        pilihan = input("Pilih menu (1-4): ")
        
        if pilihan == '1':
            antivirus.run_scan_and_heal()
        elif pilihan == '2':
            if os.path.exists(antivirus.quarantine_folder):
                files = os.listdir(antivirus.quarantine_folder)
                if files:
                    print("\n--- FILE DI KARANTINA ---")
                    for i, file in enumerate(files, 1):
                        print(f"{i}. {file}")
                else:
                    print("Karantina kosong")
            else:
                print("Folder karantina belum dibuat")
        elif pilihan == '3':
            if os.path.exists(antivirus.quarantine_folder):
                files = os.listdir(antivirus.quarantine_folder)
                if files:
                    print("\nPilih file yang akan dipulihkan:")
                    for i, file in enumerate(files, 1):
                        print(f"{i}. {file}")
                    try:
                        idx = int(input("Nomor file: ")) - 1
                        if 0 <= idx < len(files):
                            antivirus.restore_from_quarantine(files[idx])
                    except:
                        print("Input tidak valid")
                else:
                    print("Karantina kosong")
        elif pilihan == '4':
            print("Terima kasih telah menggunakan Antivirus Penawar")
            break
        else:
            print("Pilihan tidak valid")
