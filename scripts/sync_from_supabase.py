"""
Sinkronisasi data produk dari Supabase ke knowledge base AI.

Supabase (tabel "Product") adalah sumber data tunggal untuk website dan AI
Assistant. Skrip ini membaca tabel tersebut lalu menulis ulang
knowledge_base/products.json dan products.jsonl dengan format kolom yang sama
seperti hasil prepare_dataset.py dari CSV, sehingga chunk_knowledge_base.py dan
create_vector_db.py bisa dipakai tanpa perubahan.

Konfigurasi di file .env:
    DATABASE_URL=postgresql://...   (sama dengan yang dipakai Prisma)

Urutan menjalankan setiap kali data produk di Supabase berubah:
    python scripts/sync_from_supabase.py
    python scripts/build_knowledge_base.py
    python scripts/chunk_knowledge_base.py
    python scripts/create_vector_db.py
"""

import json
import os
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "knowledge_base"

QUERY = """
SELECT
    product_id, slug, category, name, variety_or_details, catalog_price,
    price, price_max, source, source_page, data_status, information_status,
    verification_notes, description, benefits, usage,
    evidence_status, evidence_scope, official_source_title, official_source_url
FROM public."Product"
WHERE product_id IS NOT NULL
ORDER BY product_id
"""

# Parameter khusus Prisma yang tidak dikenal oleh libpq/psycopg2
PRISMA_ONLY_PARAMS = {
    "pgbouncer",
    "connection_limit",
    "pool_timeout",
    "socket_timeout",
    "schema",
}


def clean_dsn(url: str) -> str:
    """Membuang parameter khusus Prisma dari DATABASE_URL."""
    parts = urlsplit(url)
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if key.lower() not in PRISMA_ONLY_PARAMS
    ]
    return urlunsplit(parts._replace(query=urlencode(query)))


def parse_benefits(raw):
    """Kolom benefits di database berupa JSON array; gabungkan menjadi teks."""
    if raw is None:
        return None

    try:
        value = json.loads(raw)
    except (TypeError, ValueError):
        return str(raw).strip() or None

    if isinstance(value, list):
        text = " ".join(str(item).strip() for item in value if item)
        return text or None

    return str(value).strip() or None


def row_to_product(row: dict) -> dict:
    """Mengubah satu baris tabel Product ke format products.json."""
    price = row.get("price")

    return {
        "product_id": row["product_id"],
        "slug": row["slug"],
        "category": row["category"],
        "product_name": row["name"],
        "variety_or_details": row.get("variety_or_details"),
        "catalog_price": row.get("catalog_price"),
        "source_page": row.get("source_page"),
        "source": row.get("source"),
        "verification_notes": row.get("verification_notes"),
        # price = 0 berarti harga belum tersedia di katalog
        "price_min": price if price else None,
        "price_max": row.get("price_max"),
        "data_status": row.get("data_status"),
        "information_status": row.get("information_status"),
        "verified_description": row.get("description"),
        "verified_benefits": parse_benefits(row.get("benefits")),
        "verified_usage": row.get("usage"),
        "official_source_title": row.get("official_source_title"),
        "official_source_url": row.get("official_source_url"),
        "evidence_scope": row.get("evidence_scope"),
        "evidence_status": row.get("evidence_status"),
    }


def fetch_products(database_url: str) -> list[dict]:
    connection = psycopg2.connect(clean_dsn(database_url))

    try:
        with connection.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cursor:
            cursor.execute(QUERY)
            rows = cursor.fetchall()
    finally:
        connection.close()

    return [row_to_product(dict(row)) for row in rows]


def main():
    load_dotenv()

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        sys.exit("DATABASE_URL belum diatur di file .env")

    products = fetch_products(database_url)

    # Jangan menimpa knowledge base dengan data kosong
    if not products:
        sys.exit("Tidak ada produk dengan product_id di tabel Product. Dibatalkan.")

    OUTPUT_DIR.mkdir(exist_ok=True)

    json_path = OUTPUT_DIR / "products.json"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(products, file, ensure_ascii=False, indent=4)

    jsonl_path = OUTPUT_DIR / "products.jsonl"

    with open(jsonl_path, "w", encoding="utf-8") as file:
        for product in products:
            file.write(json.dumps(product, ensure_ascii=False) + "\n")

    print("Sinkronisasi dari Supabase berhasil!")
    print(f"Jumlah produk: {len(products)}")
    print(f"File JSON: {json_path}")
    print(f"File JSONL: {jsonl_path}")


if __name__ == "__main__":
    main()
