"""Train an IMDb classifier or predict sentiment from a raw movie review."""
import argparse
import json
from pathlib import Path

from dataset import split_reviews

OUTPUT = Path(__file__).resolve().parent / "outputs"
MODEL = OUTPUT / "imdb_lstm.keras"
URL = "https://ai.stanford.edu/~amaas/data/sentiment/aclImdb_v1.tar.gz"


def batches(rows, tf, shuffle=False):
    texts, labels = zip(*rows)
    ds = tf.data.Dataset.from_tensor_slices((list(texts), list(labels)))
    if shuffle:
        ds = ds.shuffle(len(rows), seed=42)
    return ds.batch(64).prefetch(tf.data.AUTOTUNE)


def train(args, tf):
    keras = tf.keras
    keras.utils.set_random_seed(42)
    archive = args.archive or keras.utils.get_file("aclImdb_v1.tar.gz", origin=URL)
    train_rows, val_rows = split_reviews(archive)
    training = batches(train_rows, tf, shuffle=True)
    validation = batches(val_rows, tf)
    vectorize = keras.layers.TextVectorization(max_tokens=20000, output_sequence_length=200)
    vectorize.adapt(training.map(lambda texts, labels: texts))
    model = keras.Sequential([
        keras.Input(shape=(), dtype="string"),
        vectorize,
        keras.layers.Embedding(vectorize.vocabulary_size(), 64, mask_zero=True),
        keras.layers.LSTM(64),
        keras.layers.Dense(1, activation="sigmoid"),
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    model.summary()
    print("Training: 4,000 positive + 4,000 negative. Validation: 1,000 of each.")
    history = model.fit(training, validation_data=validation, epochs=args.epochs,
                        callbacks=[keras.callbacks.EarlyStopping(
                            monitor="val_loss", patience=2, restore_best_weights=True)])
    scores = model.evaluate(validation, return_dict=True, verbose=0)
    OUTPUT.mkdir(exist_ok=True)
    model.save(MODEL)
    report = {"training_reviews": 8000, "validation_reviews": 2000,
              "validation": scores, "history": history.history}
    (OUTPUT / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved {MODEL}\nValidation accuracy: {scores['accuracy']:.2%}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    training = commands.add_parser("train")
    training.add_argument("--archive", type=Path, help="Existing aclImdb_v1.tar.gz")
    training.add_argument("--epochs", type=int, default=6)
    prediction = commands.add_parser("predict")
    prediction.add_argument("review")
    args = parser.parse_args()
    if args.command == "train" and args.epochs < 1:
        parser.error("--epochs must be positive.")
    if args.command == "predict":
        if not args.review.strip():
            parser.error("Enter a movie review.")
        if not MODEL.is_file():
            parser.error("Train the model first with python sentiment.py train.")
    import tensorflow as tf
    if args.command == "train":
        train(args, tf)
    else:
        model = tf.keras.models.load_model(MODEL, compile=False)
        score = float(model(tf.constant([args.review.replace("<br />", " ")]), training=False)[0, 0])
        print(f"{'Positive' if score >= 0.5 else 'Negative'} (positive sentiment score: {score:.4f})")


if __name__ == "__main__":
    main()
