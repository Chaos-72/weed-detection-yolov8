import base64

b64 = """
Image code here...

"""

data = base64.b64decode(b64)

with open("annotated.jpg", "wb") as f:
    f.write(data)

# See the output image 