from chunking import split_text_into_chunks

text = """
Python is a programming language.
It is easy to learn.
Python supports object oriented programming.
Python is widely used in AI and machine learning.
React is a JavaScript library.
It is used to build user interfaces.
"""

chunks = split_text_into_chunks(
    text,
    chunk_size=100,
    overlap=20
)

for index, chunk in enumerate(chunks):

    print(f"\nChunk {index + 1}:")
    print(chunk)