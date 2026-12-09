
def load_document(file_path):
    """Read a text file and return its content."""
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    return content


def split_into_chunks(text, chunk_size=10, overlap=20):
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1")

    words = text.split()

    if not words:
        return []

    chunks = []
    start= 0

    while start < len(words):
        end = start + chunk_size

        chunk = words[start:end]
        chunks.append(" ".join(chunk))

        start += chunk_size - overlap
    return chunks