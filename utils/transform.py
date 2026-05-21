import pandas as pd
import logging

# Konfigurasi logging untuk monitoring proses transformasi
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Nilai tukar USD ke IDR
RATE = 16000


def parse_price(series):
    """Convert price from USD string to IDR."""
    # Hilangkan data yang tidak tersedia
    series = series.replace("Price Unavailable", None)

    # Hapus simbol dolar
    series = series.str.replace("$", "", regex=False)

    # Ubah ke numerik
    series = pd.to_numeric(series, errors="coerce")

    # Konversi ke rupiah
    return series * RATE


def parse_rating(series):
    """Extract numeric rating value."""
    # Ambil angka desimal dari string
    extracted = series.str.extract(r"(\d+\.\d+)")

    # Konversi ke float
    return pd.to_numeric(extracted[0], errors="coerce")


def parse_colors(series):
    """Extract number of colors."""
    # Ambil angka dari teks "3 Colors"
    extracted = series.str.extract(r"(\d+)")

    return pd.to_numeric(extracted[0], errors="coerce")


def normalize_text(series, prefix):
    """Clean text by removing prefix."""
    # Hapus prefix seperti "Size:" atau "Gender:"
    return series.str.replace(prefix, "", regex=False).str.strip()


def validate_dataframe(df):
    """Remove rows with null values."""
    before = len(df)

    # Hapus semua baris yang mengandung null
    df = df.dropna()

    after = len(df)
    logging.info(f"Removed {before - after} rows containing null values")

    return df


def enforce_types(df):
    """Ensure correct data types."""
    # Konversi tipe data sesuai kebutuhan rubric
    df["Price"] = df["Price"].astype(int)
    df["Rating"] = df["Rating"].astype(float)
    df["Colors"] = df["Colors"].astype(int)
    df["Size"] = df["Size"].astype(str)
    df["Gender"] = df["Gender"].astype(str)

    return df


def transform_data(df):
    """Main transformation pipeline."""
    try:
        logging.info("Starting transformation process")

        df = df.copy()

        # Hapus produk tidak valid
        initial = len(df)
        df = df[df["Title"] != "Unknown Product"]
        logging.info(f"Removed {initial - len(df)} invalid titles")

        # Transformasi setiap kolom
        df["Price"] = parse_price(df["Price"])
        df["Rating"] = parse_rating(df["Rating"])
        df["Colors"] = parse_colors(df["Colors"])
        df["Size"] = normalize_text(df["Size"], "Size:")
        df["Gender"] = normalize_text(df["Gender"], "Gender:")

        # Hapus nilai null hasil transformasi
        df = validate_dataframe(df)

        # Hapus duplikat
        before_dup = len(df)
        df = df.drop_duplicates()
        logging.info(f"Dropped {before_dup - len(df)} duplicate rows")

        # Pastikan tipe data sesuai
        df = enforce_types(df)

        logging.info("Transformation finished successfully")
        return df

    except Exception as e:
        logging.error(f"Transformation failed: {e}")
        return pd.DataFrame()