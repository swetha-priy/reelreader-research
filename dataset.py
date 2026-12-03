"""Read labeled Stanford IMDb training reviews and sample without replacement."""
import random
import re
import tarfile

REVIEW_PATH = re.compile(r"aclImdb/train/(pos|neg)/\d+_\d+\.txt")


def split_reviews(archive, seed=42):
    groups = {"neg": [], "pos": []}
    with tarfile.open(archive, "r|gz") as corpus:
        for member in corpus:
            match = REVIEW_PATH.fullmatch(member.name)
            if match and member.isfile():
                with corpus.extractfile(member) as stream:
                    review = stream.read().decode("utf-8").replace("<br />", " ")
                groups[match[1]].append(review)

    rng = random.Random(seed)
    train, validation = [], []
    for label, name in enumerate(("neg", "pos")):
        if len(groups[name]) < 5000:
            raise ValueError(f"Expected at least 5,000 {name} reviews in aclImdb/train.")
        selected = rng.sample(groups[name], 5000)
        train.extend((text, label) for text in selected[:4000])
        validation.extend((text, label) for text in selected[4000:])
    rng.shuffle(train)
    rng.shuffle(validation)
    return train, validation
