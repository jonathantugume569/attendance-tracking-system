with open("data.json", "r", encoding="utf-16") as f:
    text = f.read()

with open("data_utf8.json", "w", encoding="utf-8") as f:
    f.write(text)

print("Converted successfully.")