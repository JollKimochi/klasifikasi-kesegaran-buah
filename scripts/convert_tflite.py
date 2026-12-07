#!/usr/bin/env python3
"""Ekspor model Keras (``.keras``) menjadi TensorFlow Lite (``.tflite``).

Skrip ini menghasilkan berkas model yang dibaca aplikasi Android. Model
sumber adalah hasil pelatihan notebook Colab (``model_kesegaran_buah.keras``).
Format ``.keras`` tidak bisa dimuat langsung oleh runtime TensorFlow Lite di
Android, jadi model harus diekspor terlebih dahulu.

Contoh pemakaian::

    python convert_tflite.py \
        --keras ~/Downloads/model_kesegaran_buah.keras \
        --output app-android/app/src/main/assets/model.tflite
"""

from __future__ import annotations

import argparse
from pathlib import Path

import tensorflow as tf

DEFAULT_OUTPUT = Path("app-android/app/src/main/assets/model.tflite")


def parse_args() -> argparse.Namespace:
    """Baca argumen baris perintah."""
    parser = argparse.ArgumentParser(
        description="Ekspor model Keras .keras ke TensorFlow Lite .tflite (float16)."
    )
    parser.add_argument(
        "--keras",
        required=True,
        type=Path,
        help="Berkas model Keras sumber, misalnya ~/Downloads/model_kesegaran_buah.keras",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Berkas TFLite tujuan (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--float32",
        action="store_true",
        help="Matikan kuantisasi float16; hasil sekitar dua kali lebih besar.",
    )
    return parser.parse_args()


def describe_model(model: tf.keras.Model) -> None:
    """Cetak bentuk masukan/keluaran dan jumlah parameter model."""
    print(f"  Input     : {model.input_shape}")
    print(f"  Output    : {model.output_shape}")
    print(f"  Parameter : {model.count_params():,}")


def convert(keras_path: Path, output_path: Path, use_float16: bool) -> None:
    """Konversi ``keras_path`` ke TFLite dan simpan di ``output_path``."""
    keras_path = keras_path.expanduser()
    if not keras_path.is_file():
        raise SystemExit(f"Model Keras tidak ditemukan: {keras_path}")

    print(f"Memuat model: {keras_path}")
    model = tf.keras.models.load_model(keras_path)
    describe_model(model)

    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    if use_float16:
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        converter.target_spec.supported_types = [tf.float16]

    mode = "float16" if use_float16 else "float32"
    print(f"Mengonversi ke TensorFlow Lite ({mode}) ...")
    tflite_model = converter.convert()

    output_path = output_path.expanduser()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(tflite_model)

    size_mb = len(tflite_model) / (1024 * 1024)
    print(f"Tersimpan : {output_path} ({size_mb:.2f} MB)")

    # Baca ulang hasil konversi supaya kontrak model langsung terlihat.
    interpreter = tf.lite.Interpreter(model_content=tflite_model)
    interpreter.allocate_tensors()
    input_detail = interpreter.get_input_details()[0]
    output_detail = interpreter.get_output_details()[0]
    input_shape = input_detail["shape"].tolist()
    output_shape = output_detail["shape"].tolist()
    print(f"  TFLite input  : {input_shape} {input_detail['dtype'].__name__}")
    print(f"  TFLite output : {output_shape} {output_detail['dtype'].__name__}")


def main() -> None:
    """Titik masuk skrip."""
    args = parse_args()
    convert(args.keras, args.output, use_float16=not args.float32)


if __name__ == "__main__":
    main()
