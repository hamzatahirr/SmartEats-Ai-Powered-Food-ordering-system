import google.generativeai as genai

# Configure your API key
genai.configure(api_key="AIzaSyAjN5XwgEZwzQjaozSzDsnCWZnEsVPne7M")

# Initialize the model
model = genai.GenerativeModel("gemini-2.5-flash-lite")

# Your prompt
prompt = "Explain how neural networks work in simple terms."

# Generate response
response = model.generate_content(prompt)

# Print output
print(response.text)