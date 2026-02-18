import spacy
import yaml
from pathlib import Path
from typing import List, Optional


class SentenceSegmenter:
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config.yaml"

        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)

        self.nlp = spacy.load(self.config["spacy"]["model"])

        self.min_words = self.config["segmentation"]["min_words"]
        self.max_words = self.config["segmentation"]["max_words"]
        self.merge_threshold = self.config["segmentation"]["merge_threshold"]
        self.split_conjunctions = self.config["segmentation"]["split_conjunctions"]
        self.coreference_enabled = self.config["coreference"]["enabled"]

    def segment(self, text: str) -> List[str]:
        doc = self.nlp(text)

        sentences = [sent.text.strip() for sent in doc.sents]

        sentences = self._post_process(sentences)

        if self.coreference_enabled:
            sentences = self._resolve_coreferences(text, sentences)

        return sentences

    def _post_process(self, sentences: List[str]) -> List[str]:
        processed = []

        for i, sentence in enumerate(sentences):
            word_count = len(sentence.split())

            if word_count < self.merge_threshold and i < len(sentences) - 1:
                if processed:
                    processed[-1] = processed[-1] + " " + sentence
                else:
                    processed.append(sentence)
            elif word_count > self.max_words:
                split_sentences = self._split_long_sentence(sentence)
                processed.extend(split_sentences)
            else:
                processed.append(sentence)

        return processed

    def _split_long_sentence(self, sentence: str) -> List[str]:
        doc = self.nlp(sentence)

        split_points = []
        for token in doc:
            if token.text.lower() in self.split_conjunctions and token.i > 0:
                split_points.append(token.i)

        if not split_points:
            return [sentence]

        best_split = None
        best_distance = float("inf")

        target_position = len(doc) // 2
        for sp in split_points:
            distance = abs(sp - target_position)
            if distance < best_distance:
                best_distance = distance
                best_split = sp

        if best_split:
            part1 = doc[:best_split].text.strip()
            part2 = doc[best_split:].text.strip()

            if part1 and part2:
                results = [part1]
                if len(part2.split()) > self.merge_threshold:
                    results.append(part2)
                else:
                    results[-1] = results[-1] + " " + part2
                return results

        return [sentence]

    def _resolve_coreferences(
        self, original_text: str, sentences: List[str]
    ) -> List[str]:
        try:
            doc = self.nlp(original_text)
            if not doc.has_annotation("SENT_START"):
                return sentences
        except ValueError:
            return sentences

        resolved = []

        for i, sent_text in enumerate(sentences):
            resolved.append(sent_text)

        return resolved


def segment_text(text: str, config_path: Optional[str] = None) -> List[str]:
    segmenter = SentenceSegmenter(config_path)
    return segmenter.segment(text)


if __name__ == "__main__":
    test_text = "The old library stood at the corner of Maple and Elm streets, its weathered brick facade telling stories of decades past. Sunlight streamed through the tall arched windows, illuminating countless dust motes dancing in the air. Inside, the scent of aging paper and leather bindings created an atmosphere of quiet wisdom."

    results = segment_text(test_text)
    for i, sent in enumerate(results, 1):
        print(f"{i}. {sent}")
