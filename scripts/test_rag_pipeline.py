from scripts.rag_pipeline import generate_answer


# 1. Menyimpan riwayat percakapan
history = []

print("\n=== BOTANI MART AI ASSISTANT ===")
print("Ketik 'keluar' untuk mengakhiri percakapan.")


# 2. Melakukan percakapan berulang
while True:

    question = input("\nKamu: ").strip()

    if question.lower() == "keluar":
        print("\nPercakapan selesai.")
        break

    if not question:
        continue

    # 3. Memproses pertanyaan menggunakan RAG
    print("\nMemproses pertanyaan menggunakan RAG...")

    result = generate_answer(
        question=question,
        history=history
    )

    # 4. Menampilkan jawaban AI
    print("\nBot:", result["answer"])

    # 5. Menyimpan percakapan ke dalam history
    history.append({
        "role": "user",
        "content": question
    })

    history.append({
        "role": "assistant",
        "content": result["answer"]
    })

    # 6. Menampilkan detail retrieval
    if result["retrieved_chunks"]:

        print("\n=== DETAIL RETRIEVAL ===")

        for chunk in result["retrieved_chunks"]:
            print("\nChunk ID:", chunk["chunk_id"])
            print("Produk:", chunk["product_name"])
            print("Jenis:", chunk["chunk_type"])
            print("Distance:", chunk["distance"])
