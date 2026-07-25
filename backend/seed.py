"""
BiletCell — Database Seeder
Run: python seed.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, SessionLocal, Base
import app.models  # Register all models

def seed():
    print("BiletCell veritabani olusturuluyor...")
    # Drop all tables first for a fresh start with new cities
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        from app.models.user import User, UserRole
        from app.models.venue import Venue
        from app.models.sector import Sector, SectorType
        from app.models.event import Event, EventSector, EventCategory, EventStatus
        from app.models.seat import Seat

        print("Kullanicilar olusturuluyor...")
        users = [
            User(phone="05321000001", name="Admin", surname="BiletCell", email="admin@biletcell.com",
                 role=UserRole.ADMIN, is_turkcell_subscriber=True, is_active=True, otp_verified=True),
            User(phone="05321000002", name="Ayşe", surname="Organizatör", email="organizer@biletcell.com",
                 role=UserRole.ORGANIZER, is_turkcell_subscriber=True, is_active=True, otp_verified=True),
            User(phone="05321000003", name="Mehmet", surname="Yılmaz", email="mehmet@example.com",
                 role=UserRole.ORGANIZER, is_turkcell_subscriber=True, is_active=True, otp_verified=True),
            User(phone="05321000004", name="Zeynep", surname="Kaya", email="zeynep@example.com",
                 role=UserRole.CUSTOMER, is_turkcell_subscriber=True, is_active=True, otp_verified=True),
            User(phone="05321000005", name="Ali", surname="Demir", email="ali@example.com",
                 role=UserRole.CUSTOMER, is_turkcell_subscriber=True, is_active=True, otp_verified=True),
        ]
        for u in users:
            db.add(u)
        db.flush()

        print("Mekanlar olusturuluyor...")
        venues_list = [
            Venue(name="Volkswagen Arena", city="İstanbul", address="Küçükçekmece, İstanbul", capacity=22000),
            Venue(name="Ankara Arena", city="Ankara", address="Etimesgut, Ankara", capacity=15000),
            Venue(name="Zorlu PSM", city="İstanbul", address="Zorlu Center, Beşiktaş, İstanbul", capacity=3000),
            Venue(name="İzmir Atatürk Açıkhava", city="İzmir", address="Konak, İzmir", capacity=8000),
            Venue(name="Harbiye Cemil Topuzlu", city="İstanbul", address="Harbiye, Şişli, İstanbul", capacity=5000),
            Venue(name="Diyarbakır Stadyumu", city="Diyarbakır", address="Kayapınar, Diyarbakır", capacity=33000),
            Venue(name="Erzurum Kazım Karabekir", city="Erzurum", address="Yakutiye, Erzurum", capacity=21000),
            Venue(name="Trabzon Akyazı", city="Trabzon", address="Akyazı, Trabzon", capacity=40000),
        ]
        for v in venues_list:
            db.add(v)
        db.flush()

        print("Sektorler ve koltuklar olusturuluyor...")
        # VIP, KAT1, GENEL for all venues for simplicity
        all_sectors = []
        for v in venues_list:
            s_vip = Sector(venue_id=v.id, name="VIP", sector_type=SectorType.VIP, row_count=3, seat_per_row=6, color_code="#FFD700")
            s_kat1 = Sector(venue_id=v.id, name="Tribün A", sector_type=SectorType.KAT1, row_count=5, seat_per_row=10, color_code="#00A0D2")
            s_genel = Sector(venue_id=v.id, name="Genel", sector_type=SectorType.GENEL, row_count=8, seat_per_row=12, color_code="#6BBF4E")
            all_sectors.extend([s_vip, s_kat1, s_genel])

        for s in all_sectors:
            db.add(s)
        db.flush()

        # Generate seats
        seat_count = 0
        for sector in all_sectors:
            for row in range(1, sector.row_count + 1):
                for sn in range(1, sector.seat_per_row + 1):
                    label = f"{chr(64+row)}-{sn}"
                    seat = Seat(sector_id=sector.id, row_number=row, seat_number=sn, label=label)
                    db.add(seat)
                    seat_count += 1
        db.flush()
        print(f"   -> {seat_count} koltuk olusturuldu")

        print("Etkinlikler olusturuluyor...")
        import datetime
        organizer1 = users[1]
        organizer2 = users[2]

        events_data = [
            {
                "title": "Tarkan — Mega Konser 2026", "category": EventCategory.CONCERT, "venue": venues_list[0], 
                "organizer": organizer1, "date": datetime.datetime(2026, 6, 15, 21, 0), "status": EventStatus.ON_SALE,
                "cover": "https://images.unsplash.com/photo-1540039155733-5bb30b53aa14?w=800",
                "price": 750.0
            },
            {
                "title": "Amedspor — Diyarbakır Gece Maçı", "category": EventCategory.SPORTS, "venue": venues_list[5], 
                "organizer": organizer2, "date": datetime.datetime(2026, 5, 12, 19, 0), "status": EventStatus.ON_SALE,
                "cover": "https://images.unsplash.com/photo-1431324155629-1a6deb1dec8d?w=800",
                "price": 100.0
            },
            {
                "title": "Erzurum Kış Festivali 2026", "category": EventCategory.FESTIVAL, "venue": venues_list[6], 
                "organizer": organizer1, "date": datetime.datetime(2026, 12, 20, 10, 0), "status": EventStatus.UPCOMING,
                "cover": "https://images.unsplash.com/photo-1415201364774-f6f0bb35f28f?w=800",
                "price": 150.0
            },
            {
                "title": "Trabzonspor — Muhteşem Kupa", "category": EventCategory.SPORTS, "venue": venues_list[7], 
                "organizer": organizer2, "date": datetime.datetime(2026, 8, 5, 20, 0), "status": EventStatus.ON_SALE,
                "cover": "https://images.unsplash.com/photo-1574629810360-7efbbe195018?w=800",
                "price": 250.0
            },
            {
                "title": "Hamlet — Zorlu PSM", "category": EventCategory.THEATRE, "venue": venues_list[2], 
                "organizer": organizer2, "date": datetime.datetime(2026, 5, 20, 20, 30), "status": EventStatus.ON_SALE,
                "cover": "https://images.unsplash.com/photo-1507924538820-ede94a04019d?w=800",
                "price": 350.0
            },
        ]

        for ed in events_data:
            event = Event(
                title=ed["title"], description=ed.get("description", "Harika bir etkinlik!"),
                category=ed["category"], venue_id=ed["venue"].id,
                organizer_id=ed["organizer"].id, event_date=ed["date"],
                status=ed["status"], cover_image=ed["cover"],
                base_price=ed["price"], min_price=ed["price"], max_price=ed["price"]*2
            )
            db.add(event)
            db.flush()
            # Link sectors to events
            v_sectors = [s for s in all_sectors if s.venue_id == ed["venue"].id]
            for s in v_sectors:
                p = ed["price"]
                if s.sector_type == SectorType.VIP: p *= 2
                db.add(EventSector(event_id=event.id, sector_id=s.id, price=p))

        db.commit()
        print("Seed tamamlandi!")
        print("\nTest Giris Bilgileri:")
        print("-" * 40)
        print("Admin:       05321000001 / OTP: 1234")
        print("Organizator: 05321000002 / OTP: 1234")
        print("Musteri:     05321000004 / OTP: 1234")
        print("-" * 40)
        print("Paycell Test Kartlari:")
        print("   Basarili: 4242 4242 4242 4242")
        print("   Basarisiz: 4000 0000 0000 0002")

    except Exception as e:
        db.rollback()
        print(f"❌ Seed hatası: {e}")
        raise
    finally:
        db.close()



if __name__ == "__main__":
    seed()
