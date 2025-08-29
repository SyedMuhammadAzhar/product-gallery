import streamlit as st
import pandas as pd
import re
from pathlib import Path

st.set_page_config(page_title="Product Image Gallery", layout="wide")

def extract_image_urls(text: str) -> list:
    """Extract all image URLs from text."""
    if not isinstance(text, str):
        return []
    
    # Pattern for image URLs
    img_pattern = re.compile(
        r"(https?://[^\s'\"<>]+?\.(?:jpg|jpeg|png|webp|gif|bmp)(?:\?[^\s'\"<>]*)?)",
        flags=re.IGNORECASE,
    )
    matches = img_pattern.findall(text)
    
    if matches:
        return matches
    
    # Fallback: any HTTP URL
    any_url_pattern = re.compile(r"(https?://[^\s'\"<>]+)", flags=re.IGNORECASE)
    return any_url_pattern.findall(text)

def remove_duplicates(urls: list) -> list:
    """Remove duplicates while preserving order."""
    seen = set()
    result = []
    for url in urls:
        if url not in seen:
            seen.add(url)
            result.append(url)
    return result

# Load CSV file
CSV_NAME = "sample_products_photos.csv"
csv_path = Path(__file__).parent / CSV_NAME

st.title("🖼️ Product Image Gallery")

if not csv_path.exists():
    st.error(f"CSV file '{CSV_NAME}' not found in the current directory.")
    st.stop()

# Load CSV
try:
    df = pd.read_csv(csv_path)
except Exception as e:
    st.error(f"Error reading CSV: {e}")
    st.stop()

if df.empty:
    st.warning("CSV file is empty.")
    st.stop()

# Auto-detect columns
cols = list(df.columns)
product_col = next((c for c in cols if any(x in c.lower() for x in ['product', 'id', 'sku', 'name', 'node.ref'])), cols[0])
photos_col = next((c for c in cols if any(x in c.lower() for x in ['photo', 'photos', 'image', 'img', 'url'])), cols[-1])

# Sidebar controls
st.sidebar.header("Settings")
images_per_row = st.sidebar.slider("Images per row", min_value=2, max_value=6, value=4)

# Process data
product_images = {}
for _, row in df.iterrows():
    product_id = str(row.get(product_col, "")).strip()
    if not product_id or pd.isna(product_id):
        continue
    
    photos_data = row.get(photos_col, "")
    image_urls = extract_image_urls(str(photos_data))
    
    if image_urls:
        if product_id not in product_images:
            product_images[product_id] = []
        product_images[product_id].extend(image_urls)

# Remove duplicates for each product
for product_id in product_images:
    product_images[product_id] = remove_duplicates(product_images[product_id])

if not product_images:
    st.warning("No images found in the data.")
    st.stop()

# Display products and images
st.write(f"Found **{len(product_images)}** products with images")
st.write("---")

for product_id, images in product_images.items():
    st.subheader(f"📦 {product_id}")
    st.caption(f"{len(images)} image(s)")
    
    # Display images in rows with individual copy buttons
    for i in range(0, len(images), images_per_row):
        row_images = images[i:i + images_per_row]
        cols = st.columns(images_per_row)  # Always create the same number of columns
        
        for j, col in enumerate(cols):
            with col:
                if j < len(row_images):  # Only display image if we have one
                    img_url = row_images[j]
                    img_index = i + j
                    try:
                        # Display image with click to expand
                        st.image(img_url, use_container_width=True)
                        # Copy button for this specific image
                        if st.button(f"📋 Copy", key=f"copy_{product_id}_{img_index}"):
                            st.code(img_url, language="text")
                            st.success("✅ URL ready to copy!")
                    except Exception:
                        st.error("❌ Failed to load image")
                # Empty columns will just be blank
    
    st.write("---")