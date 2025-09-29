from typing import List, Dict

class TinyNER:
    def __init__(self):
        self.ready = False
        try:
            import spacy
            self.nlp_en = spacy.load("en_core_web_sm")
            self.ready = True
        except Exception:
            self.nlp_en = None

    def predict(self, text: str, lang: str = "vi") -> List[Dict]:
        spans = []
        if lang == "en" and self.nlp_en:
            doc = self.nlp_en(text)
            for ent in doc.ents:
                map_ = {"PERSON": "NAME", "GPE": "ADDRESS", "LOC": "ADDRESS", "ORG": "ORG", "DATE": "DATE"}
                if ent.label_ in map_:
                    spans.append({
                        "type": map_[ent.label_],
                        "start": ent.start_char,
                        "end": ent.end_char,
                        "confidence": 0.70,
                    })
        # For Vietnamese: integrate HF model later (optional)
        return spans

NER = TinyNER()
