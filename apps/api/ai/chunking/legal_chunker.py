from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_legal_text(text: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=[
            "\n\n",
            "\n",
            "Section ",
            "Clause ",
            ". ",
            " "
        ],
    )

    return splitter.split_text(text)
