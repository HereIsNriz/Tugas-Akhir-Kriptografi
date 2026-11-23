"""Re-record an existing MediLock account from the server console."""
import argparse
from getpass import getpass

from medilock_store import Store


def main():
    parser = argparse.ArgumentParser(description="Rekam ulang wajah akun MediLock di laptop server.")
    parser.add_argument("username")
    parser.add_argument("--database", help="Pilih salinan database MediLock untuk pengujian.")
    args = parser.parse_args()
    store = Store(args.database) if args.database else Store()
    if not store.path.is_file():
        parser.error("Database MediLock tidak ditemukan.")
    try:
        store.require_dongle()
        password = getpass("Password akun: ")
        store.migrate()
        store.reenroll(args.username.strip().lower(), password)
    except ValueError as error:
        parser.error(str(error))
    print("Profil wajah direkam ulang. Silakan masuk kembali.")


if __name__ == "__main__":
    main()
