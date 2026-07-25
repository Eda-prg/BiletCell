-- ============================================================
-- BiletCell — MySQL Seed Data (DML)
-- Turkcell CodeNight 2026
-- ============================================================

USE biletcell;

-- ─── Users ──────────────────────────────────────────────────
INSERT INTO users (phone, name, surname, email, role, is_turkcell_subscriber, is_active, otp_verified) VALUES
('05321000001', 'Admin', 'BiletCell', 'admin@biletcell.com', 'ADMIN', TRUE, TRUE, TRUE),
('05321000002', 'Ayşe', 'Organizatör', 'organizer@biletcell.com', 'ORGANIZER', TRUE, TRUE, TRUE),
('05321000003', 'Mehmet', 'Yılmaz', 'mehmet@example.com', 'ORGANIZER', TRUE, TRUE, TRUE),
('05321000004', 'Zeynep', 'Kaya', 'zeynep@example.com', 'CUSTOMER', TRUE, TRUE, TRUE),
('05321000005', 'Ali', 'Demir', 'ali@example.com', 'CUSTOMER', TRUE, TRUE, TRUE),
('05321000006', 'Fatma', 'Çelik', 'fatma@example.com', 'CUSTOMER', FALSE, TRUE, TRUE);

-- ─── Venues ─────────────────────────────────────────────────
INSERT INTO venues (name, city, address, capacity) VALUES
('Volkswagen Arena', 'İstanbul', 'Küçükçekmece, Florya Mh., İstanbul', 22000),
('Ankara Arena', 'Ankara', 'Etimesgut, Barbaros Mh., Ankara', 15000),
('Zorlu PSM', 'İstanbul', 'Levazım Mh., Zorlu Center, Beşiktaş, İstanbul', 3000),
('İzmir Atatürk Açıkhava', 'İzmir', 'Konak, İzmir', 8000),
('Harbiye Cemil Topuzlu', 'İstanbul', 'Harbiye, Şişli, İstanbul', 5000);

-- ─── Sectors for Venue 1 (Volkswagen Arena) ─────────────────
INSERT INTO sectors (venue_id, name, sector_type, row_count, seat_per_row, color_code) VALUES
(1, 'VIP Tribün', 'VIP', 5, 10, '#FFD700'),
(1, 'Kat 1', 'KAT1', 8, 15, '#00A0D2'),
(1, 'Kat 2', 'KAT2', 10, 20, '#005F8E'),
(1, 'Balkon', 'BALKON', 6, 25, '#7B68EE');

-- ─── Sectors for Venue 2 (Ankara Arena) ─────────────────────
INSERT INTO sectors (venue_id, name, sector_type, row_count, seat_per_row, color_code) VALUES
(2, 'VIP Alan', 'VIP', 4, 8, '#FFD700'),
(2, 'Kat 1', 'KAT1', 6, 12, '#00A0D2'),
(2, 'Genel', 'GENEL', 10, 18, '#6BBF4E');

-- ─── Sectors for Venue 3 (Zorlu PSM) ────────────────────────
INSERT INTO sectors (venue_id, name, sector_type, row_count, seat_per_row, color_code) VALUES
(3, 'VIP Koltuk', 'VIP', 3, 8, '#FFD700'),
(3, 'Orkestra', 'KAT1', 5, 10, '#00A0D2'),
(3, 'Balkon', 'BALKON', 4, 12, '#7B68EE');

-- ─── Sectors for Venue 4 (İzmir Açıkhava) ───────────────────
INSERT INTO sectors (venue_id, name, sector_type, row_count, seat_per_row, color_code) VALUES
(4, 'VIP', 'VIP', 3, 10, '#FFD700'),
(4, 'Ön Alan', 'KAT1', 5, 15, '#00A0D2'),
(4, 'Genel', 'GENEL', 8, 20, '#6BBF4E');

-- ─── Sectors for Venue 5 (Harbiye) ──────────────────────────
INSERT INTO sectors (venue_id, name, sector_type, row_count, seat_per_row, color_code) VALUES
(5, 'VIP', 'VIP', 4, 8, '#FFD700'),
(5, 'Orkestra', 'KAT1', 6, 10, '#00A0D2'),
(5, 'Üst', 'BALKON', 5, 12, '#7B68EE');

-- ─── Events ─────────────────────────────────────────────────
INSERT INTO events (title, description, category, venue_id, organizer_id, event_date, status, cover_image, base_price, min_price, max_price) VALUES
(
    'Tarkan — Mega Konser 2026',
    'Türkiye''nin en büyük pop sanatçısı Tarkan, muhteşem sahnesiyle İstanbul''da! Yeni albümü ve eskiye dönük hitleriyle unutulmaz bir gece sizi bekliyor.',
    'CONCERT', 1, 2,
    '2026-06-15 21:00:00', 'ON_SALE',
    'https://images.unsplash.com/photo-1540039155733-5bb30b53aa14?w=800',
    350.00, 350.00, 1500.00
),
(
    'Hamlet — Devlet Tiyatroları',
    'Shakespeare''in zamansız eseri Hamlet, Devlet Tiyatroları''nın başarılı kadrosuyla sahneye taşınıyor. Zorlu PSM''nin büyüleyici atmosferinde sanatla buluşun.',
    'THEATRE', 3, 3,
    '2026-05-20 20:30:00', 'ON_SALE',
    'https://images.unsplash.com/photo-1507924538820-ede94a04019d?w=800',
    200.00, 200.00, 600.00
),
(
    'Galatasaray — Fenerbahçe Derbisi',
    'Türk futbolunun en büyük derbisi! Galatasaray vs Fenerbahçe maçının dev tribünlerde yaşamak için biletinizi şimdi alın.',
    'SPORTS', 2, 2,
    '2026-05-10 19:00:00', 'ON_SALE',
    'https://images.unsplash.com/photo-1431324155629-1a6deb1dec8d?w=800',
    150.00, 150.00, 500.00
),
(
    'İzmir Jazz Festivali',
    'Bu yıl 15. kez düzenlenen İzmir Jazz Festivali''nde dünyaca ünlü sanatçılar İzmir''in açık havasında performanslarını sunacak.',
    'FESTIVAL', 4, 3,
    '2026-07-01 18:00:00', 'ON_SALE',
    'https://images.unsplash.com/photo-1415201364774-f6f0bb35f28f?w=800',
    100.00, 100.00, 350.00
),
(
    'Cem Yılmaz — Yeni Stand-up Şovu',
    'Türkiye''nin en sevilen komedyeni Cem Yılmaz, yeni stand-up şovuyla İstanbul sahnesinde! Güldürürken düşündüren, eğlendirirken etkileyen bir akşam.',
    'STANDUP', 5, 2,
    '2026-06-05 21:00:00', 'ON_SALE',
    'https://images.unsplash.com/photo-1585699324551-f6c309eedeca?w=800',
    180.00, 180.00, 500.00
),
(
    'Tech Summit Ankara 2026',
    'Türkiye''nin en büyük teknoloji konferansı! Yapay zeka, blockchain ve geleceğin teknolojileri hakkında dünya liderlerinden ilham alın.',
    'CONFERENCE', 2, 3,
    '2026-08-15 09:00:00', 'UPCOMING',
    'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=800',
    250.00, 250.00, 800.00
),
(
    'Duman — Akustik Gece',
    'Türk rock müziğinin efsanesi Duman, akustik aranjmanlarla Harbiye''de! Müziğin ruhunu hissedeceğiniz özel bir gece.',
    'CONCERT', 5, 2,
    '2026-05-30 21:00:00', 'ON_SALE',
    'https://images.unsplash.com/photo-1501386761578-eac5c94b800a?w=800',
    220.00, 220.00, 700.00
);

-- ─── Event Sectors (pricing) ─────────────────────────────────
-- Event 1: Tarkan (Venue 1 — sectors 1,2,3,4)
INSERT INTO event_sectors (event_id, sector_id, price) VALUES
(1, 1, 1500.00), (1, 2, 750.00), (1, 3, 450.00), (1, 4, 350.00);

-- Event 2: Hamlet (Venue 3 — sectors 9,10,11)
INSERT INTO event_sectors (event_id, sector_id, price) VALUES
(2, 9, 600.00), (2, 10, 350.00), (2, 11, 200.00);

-- Event 3: Derbi (Venue 2 — sectors 5,6,7)
INSERT INTO event_sectors (event_id, sector_id, price) VALUES
(3, 5, 500.00), (3, 6, 300.00), (3, 7, 150.00);

-- Event 4: Jazz (Venue 4 — sectors 12,13,14)
INSERT INTO event_sectors (event_id, sector_id, price) VALUES
(4, 12, 350.00), (4, 13, 200.00), (4, 14, 100.00);

-- Event 5: Cem Yılmaz (Venue 5 — sectors 15,16,17)
INSERT INTO event_sectors (event_id, sector_id, price) VALUES
(5, 15, 500.00), (5, 16, 300.00), (5, 17, 180.00);

-- Event 6: Tech Summit (Venue 2 — sectors 5,6,7)
INSERT INTO event_sectors (event_id, sector_id, price) VALUES
(6, 5, 800.00), (6, 6, 500.00), (6, 7, 250.00);

-- Event 7: Duman (Venue 5 — sectors 15,16,17)
INSERT INTO event_sectors (event_id, sector_id, price) VALUES
(7, 15, 700.00), (7, 16, 450.00), (7, 17, 220.00);

-- ─── Generate Seats (stored procedure approach via INSERT) ───
-- Venue 1 Sector 1: VIP 5x10 = 50 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 1, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10) s;

-- Venue 1 Sector 2: Kat1 8x15 = 120 seats (rows 1-8, seats 1-15)
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 2, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10 UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15) s;

-- Venue 3 Sector 9: VIP 3x8 = 24 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 9, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8) s;

-- Venue 3 Sector 10: Orkestra 5x10 = 50 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 10, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10) s;

-- Venue 3 Sector 11: Balkon 4x12 = 48 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 11, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10 UNION SELECT 11 UNION SELECT 12) s;

-- Venue 2 Sector 5: VIP 4x8 = 32 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 5, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8) s;

-- Venue 2 Sector 6: Kat1 6x12 = 72 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 6, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10 UNION SELECT 11 UNION SELECT 12) s;

-- Venue 4 Sector 12: VIP 3x10 = 30 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 12, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10) s;

-- Venue 4 Sector 13: Ön Alan 5x15 = 75 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 13, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10 UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15) s;

-- Venue 5 Sector 15: VIP 4x8 = 32 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 15, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8) s;

-- Venue 5 Sector 16: Orkestra 6x10 = 60 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 16, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10) s;

-- Venue 5 Sector 17: Üst 5x12 = 60 seats
INSERT INTO seats (sector_id, row_number, seat_number, label)
SELECT 17, r.n, s.n, CONCAT(CHAR(64+r.n), '-', s.n)
FROM
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5) r,
  (SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10 UNION SELECT 11 UNION SELECT 12) s;
