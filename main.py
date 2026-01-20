from db import SessionLocal
from models import Site
from scrape import scrape_site

db = SessionLocal()

def main():
    print("Vietnes rasmošanas funkcionalitāte")
    try:
        sites = db.query(Site).all()

        print("Rasmojamās vietnes:")
        for s in sites:
            print(f"{s.site_id}:  {s.name}")

        while True:
            command = input(">>> ").strip().lower()

            if command == "q":
                break

            site_id = int(command)

            try:
                scrape_site(site_id)
                print(f"Vietne rasmota\n")

            except Exception as e:
                print(f"Kļūda: {e}\n")

    finally:
        db.close()


if __name__ == "__main__":
    main()
