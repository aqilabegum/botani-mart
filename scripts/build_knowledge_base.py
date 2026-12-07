import json
from pathlib import Path

# Menentukan lokasi project
BASE_DIR = Path(__file__).resolve().parent.parent

# Sumber data: hasil sinkronisasi dari Supabase (scripts/sync_from_supabase.py)
DATA_PATH = BASE_DIR / "knowledge_base" / "products.json"

# Lokasi output knowledge base
OUTPUT_DIR = BASE_DIR / "knowledge_base"
OUTPUT_DIR.mkdir(exist_ok=True)

# Membaca data produk
with open(DATA_PATH, "r", encoding="utf-8") as file:
    products = json.load(file)

# Fungsi untuk mengubah nilai kosong menjadi teks aman
def clean_value(value):
    if value is None:
        return ""
    return str(value).strip()


# Menampung seluruh dokumen
documents = []

for row in products:

    product_id = clean_value(row.get("product_id"))
    product_name = clean_value(row.get("product_name"))
    category = clean_value(row.get("category"))

    variety = clean_value(row.get("variety_or_details"))
    price = clean_value(row.get("catalog_price"))

    description = clean_value(row.get("verified_description"))
    benefits = clean_value(row.get("verified_benefits"))
    usage = clean_value(row.get("verified_usage"))

    evidence_status = clean_value(row.get("evidence_status"))
    evidence_scope = clean_value(row.get("evidence_scope"))

    source_title = clean_value(row.get("official_source_title"))
    source_url = clean_value(row.get("official_source_url"))

    # Membentuk isi dokumen
    content = f"""
PRODUCT ID: {product_id}

PRODUCT NAME: {product_name}

CATEGORY: {category}

VARIETY OR DETAILS:
{variety if variety else "Belum tersedia"}

CATALOG PRICE:
{price if price else "Belum tersedia"}

VERIFIED DESCRIPTION:
{description if description else "Belum tersedia"}

VERIFIED BENEFITS:
{benefits if benefits else "Belum tersedia"}

VERIFIED USAGE:
{usage if usage else "Belum tersedia"}

EVIDENCE STATUS:
{evidence_status}

EVIDENCE SCOPE:
{evidence_scope}

SOURCE TITLE:
{source_title}

SOURCE URL:
{source_url}
""".strip()

    # Metadata dokumen
    metadata = {
        "product_id": product_id,
        "product_name": product_name,
        "category": category,
        "evidence_status": evidence_status,
        "source_title": source_title,
        "source_url": source_url,
        "document_type": "product_knowledge"
    }

    documents.append({
        "id": product_id,
        "content": content,
        "metadata": metadata
    })


# Menyimpan dokumen dalam format JSON
json_path = OUTPUT_DIR / "product_documents.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(
        documents,
        file,
        ensure_ascii=False,
        indent=4
    )


# Menyimpan dokumen dalam format JSONL
jsonl_path = OUTPUT_DIR / "product_documents.jsonl"

with open(jsonl_path, "w", encoding="utf-8") as file:
    for document in documents:
        file.write(
            json.dumps(document, ensure_ascii=False) + "\n"
        )


# Menampilkan hasil
print("Knowledge Base berhasil dibuat!")
print(f"Jumlah dokumen: {len(documents)}")
print(f"File JSON: {json_path}")
print(f"File JSONL: {jsonl_path}")

# Menampilkan contoh dokumen pertama
print("\nCONTOH DOKUMEN:")
print(json.dumps(
    documents[0],
    ensure_ascii=False,
    indent=4
))
