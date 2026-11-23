import argparse
from getpass import getpass
import os

import medilock_core as core
from medilock_store import Store


def main():
    parser = argparse.ArgumentParser(description="Buat administrator pertama MediLock.")
    parser.add_argument("username")
    args = parser.parse_args()
    if os.getenv("MEDILOCK_DEMO") == "1":
        core.DONGLE_WAJIB = False
    password = getpass("Password administrator: ")
    if password != getpass("Ulangi password: "):
        parser.error("Password tidak cocok.")
    store = Store()
    store.migrate()
    try:
        store.register(args.username.strip().lower(), password, first_admin=True)
    except ValueError as error:
        parser.error(str(error))
    print("Administrator dibuat.")


if __name__ == "__main__":
    main()
