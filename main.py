from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel
from datetime import date, datetime
import os

app = FastAPI()


DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL tidak ditemukan di lingkungan.")
    
class Unit(BaseModel):
    merk: str
    tipe: str
    tahun: int
    warna: str
    harga_beli: int
    harga_jual: int
    status: str

class BiayaUnit(BaseModel):
    unit_id: int
    tanggal: date
    deskripsi: str
    jumlah: int
    
# Tambahkan kode ini di bagian bawah BiayaUnit
class Transaksi(BaseModel):
    unit_id: int | None = None
    jenis: str
    nama_pihak: str | None = None
    ktp: str | None = None
    tanggal: date
    harga: int
    metode: str | None = None
    nomor_kwitansi: str | None = None
    lunas: bool
    
class Photos(BaseModel):
    unit_id: int
    url: str
    kategori: str

def get_db_connection():
    """Fungsi untuk membuat koneksi ke database."""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        return conn
    except Exception as e:
        print(f"Error: Tidak dapat terhubung ke database. {e}")
        return None

@app.get("/")
def read_root():
    """Endpoint root untuk menguji server."""
    return {"message": "Selamat datang di API Annisa Motor!"}

@app.get("/units")
def get_all_units():
    """Endpoint untuk mendapatkan semua data unit mobil."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, merk, tipe, tahun, warna, harga_beli, harga_jual, status FROM units;")
        units = cursor.fetchall()
        
        columns = [desc[0] for desc in cursor.description]
        units_list = [dict(zip(columns, row)) for row in units]
        
        return {"data": units_list}
    except Exception as e:
        print(f"Error saat mengambil data units: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memproses data.")
    finally:
        cursor.close()
        conn.close()

@app.get("/units/{unit_id}")
def get_unit_by_id(unit_id: int):
    """Endpoint untuk mendapatkan data unit mobil berdasarkan ID."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, merk, tipe, tahun, warna, harga_beli, harga_jual, status FROM units WHERE id = %s;", (unit_id,))
        unit = cursor.fetchone()
        
        if unit is None:
            raise HTTPException(status_code=404, detail="Unit tidak ditemukan.")
            
        columns = [desc[0] for desc in cursor.description]
        unit_dict = dict(zip(columns, unit))
        
        return {"data": unit_dict}
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error saat mengambil unit berdasarkan ID: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memproses data.")
    finally:
        cursor.close()
        conn.close()

@app.post("/units")
def create_unit(unit: Unit):
    """Endpoint untuk menambahkan data unit mobil baru."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        query = """
            INSERT INTO units (merk, tipe, tahun, warna, harga_beli, harga_jual, status, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;
        """
        values = (
            unit.merk,
            unit.tipe,
            unit.tahun,
            unit.warna,
            unit.harga_beli,
            unit.harga_jual,
            unit.status,
            datetime.now()
        )
        
        cursor.execute(query, values)
        unit_id = cursor.fetchone()[0]
        conn.commit()
        
        return {"message": "Unit berhasil ditambahkan", "id": unit_id}
    except Exception as e:
        conn.rollback()
        print(f"Error saat menambahkan unit: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat menambahkan unit.")
    finally:
        cursor.close()
        conn.close()

@app.put("/units/{unit_id}")
def update_unit(unit_id: int, unit: Unit):
    """Endpoint untuk memperbarui data unit mobil berdasarkan ID."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        query = """
            UPDATE units
            SET merk = %s, tipe = %s, tahun = %s, warna = %s, harga_beli = %s, harga_jual = %s, status = %s
            WHERE id = %s;
        """
        values = (
            unit.merk,
            unit.tipe,
            unit.tahun,
            unit.warna,
            unit.harga_beli,
            unit.harga_jual,
            unit.status,
            unit_id
        )
        
        cursor.execute(query, values)
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Unit tidak ditemukan.")
            
        conn.commit()
        
        return {"message": "Unit berhasil diperbarui", "id": unit_id}
    except HTTPException as e:
        conn.rollback()
        raise e
    except Exception as e:
        conn.rollback()
        print(f"Error saat memperbarui unit: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memperbarui unit.")
    finally:
        cursor.close()
        conn.close()

@app.delete("/units/{unit_id}")
def delete_unit(unit_id: int):
    """Endpoint untuk menghapus data unit mobil berdasarkan ID."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM units WHERE id = %s;", (unit_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Unit tidak ditemukan.")
            
        conn.commit()
        
        return {"message": "Unit berhasil dihapus"}
    except HTTPException as e:
        conn.rollback()
        raise e
    except Exception as e:
        conn.rollback()
        print(f"Error saat menghapus unit: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat menghapus unit.")
    finally:
        cursor.close()
        conn.close()

@app.post("/biaya_unit")
def create_biaya_unit(biaya: BiayaUnit):
    """Endpoint untuk menambahkan data biaya baru untuk sebuah unit."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        # Periksa apakah unit_id ada di tabel units
        cursor.execute("SELECT id FROM units WHERE id = %s;", (biaya.unit_id,))
        unit_exists = cursor.fetchone()
        if not unit_exists:
            raise HTTPException(status_code=404, detail="Unit tidak ditemukan.")

        query = """
            INSERT INTO biaya_unit (unit_id, tanggal, deskripsi, jumlah)
            VALUES (%s, %s, %s, %s) RETURNING id;
        """
        values = (biaya.unit_id, biaya.tanggal, biaya.deskripsi, biaya.jumlah)
        
        cursor.execute(query, values)
        biaya_id = cursor.fetchone()[0]
        conn.commit()
        
        return {"message": "Biaya unit berhasil ditambahkan", "id": biaya_id}
    except HTTPException as e:
        conn.rollback()
        raise e
    except Exception as e:
        conn.rollback()
        print(f"Error saat menambahkan biaya unit: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat menambahkan biaya unit.")
    finally:
        cursor.close()
        conn.close()

@app.get("/biaya_unit/{unit_id}")
def get_biaya_unit(unit_id: int):
    """Endpoint untuk mendapatkan semua data biaya berdasarkan ID unit."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, unit_id, tanggal, deskripsi, jumlah FROM biaya_unit WHERE unit_id = %s;", (unit_id,))
        biaya_units = cursor.fetchall()
        
        if not biaya_units:
            return {"message": "Tidak ada data biaya untuk unit ini."}
            
        columns = [desc[0] for desc in cursor.description]
        biaya_list = [dict(zip(columns, row)) for row in biaya_units]
        
        return {"data": biaya_list}
    except Exception as e:
        print(f"Error saat mengambil data biaya unit: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memproses data.")
    finally:
        cursor.close()
        conn.close()
        
@app.post("/transaksi")
def create_transaksi(transaksi: Transaksi):
    """Endpoint untuk menambahkan data transaksi baru."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        # Periksa apakah unit_id ada di tabel units jika ada
        if transaksi.unit_id is not None:
            cursor.execute("SELECT id FROM units WHERE id = %s;", (transaksi.unit_id,))
            unit_exists = cursor.fetchone()
            if not unit_exists:
                raise HTTPException(status_code=404, detail="Unit tidak ditemukan.")

        query = """
            INSERT INTO transaksi (unit_id, jenis, nama_pihak, ktp, tanggal, harga, metode, nomor_kwitansi, lunas)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;
        """
        values = (
            transaksi.unit_id,
            transaksi.jenis,
            transaksi.nama_pihak,
            transaksi.ktp,
            transaksi.tanggal,
            transaksi.harga,
            transaksi.metode,
            transaksi.nomor_kwitansi,
            transaksi.lunas
        )
        
        cursor.execute(query, values)
        transaksi_id = cursor.fetchone()[0]
        conn.commit()
        
        return {"message": "Transaksi berhasil ditambahkan", "id": transaksi_id}
    except HTTPException as e:
        conn.rollback()
        raise e
    except Exception as e:
        conn.rollback()
        print(f"Error saat menambahkan transaksi: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat menambahkan transaksi.")
    finally:
        cursor.close()
        conn.close()
        
@app.get("/transaksi/{unit_id}")
def get_transaksi_by_unit_id(unit_id: int):
    """Endpoint untuk mendapatkan semua data transaksi berdasarkan ID unit."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, unit_id, jenis, nama_pihak, ktp, tanggal, harga, metode, nomor_kwitansi, lunas FROM transaksi WHERE unit_id = %s;", (unit_id,))
        transaksi_list = cursor.fetchall()
        
        if not transaksi_list:
            return {"message": "Tidak ada data transaksi untuk unit ini."}
            
        columns = [desc[0] for desc in cursor.description]
        transaksi_data = [dict(zip(columns, row)) for row in transaksi_list]
        
        return {"data": transaksi_data}
    except Exception as e:
        print(f"Error saat mengambil data transaksi: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memproses data.")
    finally:
        cursor.close()
        conn.close()
        
@app.post("/photos")
def create_photo(photo: Photos):
    """Endpoint untuk menambahkan URL foto baru untuk sebuah unit."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM units WHERE id = %s;", (photo.unit_id,))
        unit_exists = cursor.fetchone()
        if not unit_exists:
            raise HTTPException(status_code=404, detail="Unit tidak ditemukan.")

        query = """
            INSERT INTO photos (unit_id, url, kategori, uploaded_at)
            VALUES (%s, %s, %s, %s) RETURNING id;
        """
        values = (photo.unit_id, photo.url, photo.kategori, datetime.now())
        
        cursor.execute(query, values)
        photo_id = cursor.fetchone()[0]
        conn.commit()
        
        return {"message": "Foto berhasil ditambahkan", "id": photo_id}
    except HTTPException as e:
        conn.rollback()
        raise e
    except Exception as e:
        conn.rollback()
        print(f"Error saat menambahkan foto: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat menambahkan foto.")
    finally:
        cursor.close()
        conn.close()
        
@app.get("/photos/{unit_id}")
def get_photos_by_unit_id(unit_id: int):
    """Endpoint untuk mendapatkan semua foto berdasarkan ID unit."""
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Tidak dapat terhubung ke database.")
    
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, unit_id, url, kategori FROM photos WHERE unit_id = %s;", (unit_id,))
        photos = cursor.fetchall()
        
        if not photos:
            return {"message": "Tidak ada foto untuk unit ini."}
            
        columns = [desc[0] for desc in cursor.description]
        photos_list = [dict(zip(columns, row)) for row in photos]
        
        return {"data": photos_list}
    except Exception as e:
        print(f"Error saat mengambil foto: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan saat memproses data.")
    finally:
        cursor.close()
        conn.close()