"""Mock heavy NLP dependencies before any test imports trigger module loading.

All mocks must be installed in sys.modules before markdownlp is imported,
because md_auto_tags.py runs spacy.load() and instantiates pke model classes
at module level.
"""

import sys
from unittest.mock import MagicMock

import yaml  # stdlib-safe; used to make YAML mocks return real parsed dicts

# ── spacy ──────────────────────────────────────────────────────────────────
_mock_spacy = MagicMock()
_mock_spacy.load.return_value = MagicMock()
sys.modules.setdefault("spacy", _mock_spacy)
sys.modules.setdefault("spacy.cli", MagicMock())

# ── pattern ────────────────────────────────────────────────────────────────
_mock_pattern_en = MagicMock()
_mock_pattern_en.singularize.side_effect = lambda w: w  # identity: no singularisation
_mock_pattern_en.wordnet.synsets.return_value = []  # no WordNet lookups
sys.modules.setdefault("pattern", MagicMock())
sys.modules.setdefault("pattern.text", MagicMock())
sys.modules.setdefault("pattern.text.en", _mock_pattern_en)

# ── pke ────────────────────────────────────────────────────────────────────
# pke.lang.stopwords must return a real set so set-union operations work.
_mock_stopwords = MagicMock()
_mock_stopwords.get.return_value = set()
_mock_pke_lang = MagicMock()
_mock_pke_lang.stopwords = _mock_stopwords
sys.modules["pke.lang"] = _mock_pke_lang
sys.modules.setdefault("pke", MagicMock())


# Each pke model class needs a real __name__ string so the MODELS dict
# comprehension (model.__name__ as key) works at module import time.
def _named_mock(name: str) -> MagicMock:
    m = MagicMock()
    m.__name__ = name
    return m


_mock_tfidf = _named_mock("TfIdf")
_mock_topicalpagerank = _named_mock("TopicalPageRank")
_mock_kpminer = _named_mock("KPMiner")
_mock_kea = _named_mock("Kea")

_mock_pke_unsupervised = MagicMock()
_mock_pke_unsupervised.TfIdf = _mock_tfidf
_mock_pke_unsupervised.TopicalPageRank = _mock_topicalpagerank
_mock_pke_unsupervised.KPMiner = _mock_kpminer

_mock_pke_supervised = MagicMock()
_mock_pke_supervised.Kea = _mock_kea

sys.modules["pke.supervised"] = _mock_pke_supervised
sys.modules["pke.unsupervised"] = _mock_pke_unsupervised

# ── html22text ─────────────────────────────────────────────────────────────
_mock_html22text_mod = MagicMock()
_mock_html22text_mod.html22text.return_value = "mocked plain text content"
sys.modules.setdefault("html22text", _mock_html22text_mod)

# ── yaplon ─────────────────────────────────────────────────────────────────
# Use real PyYAML so YAML round-trips work correctly in tests.
_mock_oyaml = MagicMock()
_mock_oyaml.read_yaml.side_effect = yaml.safe_load
_mock_oyaml.yaml_dumps.side_effect = lambda d: yaml.dump(
    d, default_flow_style=False, allow_unicode=True
)
_mock_yaplon = MagicMock()
_mock_yaplon.oyaml = _mock_oyaml
sys.modules["yaplon"] = _mock_yaplon
sys.modules["yaplon.oyaml"] = _mock_oyaml
