"""
Master NLP pipeline with RAG support.
Input text → preprocess → NER → classify → RAG retrieve → generate draft
"""

import asyncio
import logging
import re
from typing import Dict, List, Optional, Tuple

try:
    import spacy
except ImportError:
    from app.nlp import mock_spacy as spacy

from app.core.config import settings
from app.nlp.classifier import CaseClassifier
from app.nlp.fact_sheet import normalize_amount_inr
from app.nlp.generator import LegalDraftGenerator
from app.nlp.generator.engine import EngineChoice
from app.nlp.generator.generator import SectionResult
from app.nlp.generator.template import PARTICULARS_HEADING
from app.nlp.language import amounts_in, detect_language, event_dates, format_date, format_inr, monthly_amounts, named_parties, with_gloss
from app.nlp.mock_spacy import MockNLP
from app.nlp.ner import LegalNERExtractor
from app.nlp.parties import sides
from app.nlp.preprocessor import LegalTextPreprocessor
from app.nlp.retriever import LegalRAGRetriever

logger = logging.getLogger(__name__)

_COURT_RE = re.compile(r"\b(?:courts?|tribunal|forum|commission|bench)\b", re.IGNORECASE)


def _split_jurisdiction(jurisdiction: Optional[str]) -> Tuple[str, str]:
    """'Guntur District Court, Guntur, Andhra Pradesh' -> (court, place). Either may be ''."""
    parts = [part.strip() for part in (jurisdiction or "").split(",") if part.strip()]
    court = next((part for part in parts if _COURT_RE.search(part)), "")
    return court, ", ".join(part for part in parts if part != court)


def _merge_statutes(stated: Optional[str], detected: List[str]) -> List[str]:
    """What the user typed first, then statutes found in the text that it does not already cover."""
    merged = [stated.strip()] if stated and stated.strip() else []
    for statute in sorted(set(detected), key=lambda s: (-len(s), s)):
        if not any(re.search(rf"\b{re.escape(statute)}(?!\w)", known, re.IGNORECASE) for known in merged):
            merged.append(statute)
    return merged


def _event_date(description: str) -> str:
    """The day of the dispute, when the facts leave no doubt which day that is."""
    dates = event_dates(description.partition(PARTICULARS_HEADING)[0])
    return format_date(dates[0]) if len(dates) == 1 else ""


def _claim_amount(relief: str, amounts_in_facts: List[str], description: str = "") -> str:
    """The amount in dispute as 'Rs. X', or '' when none or several different ones are mentioned.

    With several amounts there is no telling which one is claimed, so the draft asks instead of guessing.
    """
    rates = monthly_amounts(f"{relief}\n{description}")
    in_relief = [m for pattern in LegalNERExtractor.MONEY_PATTERNS for m in re.findall(pattern, relief, re.IGNORECASE)]
    by_value: Dict[int, str] = {}
    for text in sorted(in_relief or amounts_in_facts):
        value = normalize_amount_inr(text)
        if value and value not in rates:
            by_value.setdefault(value, text)
    if not by_value:
        # Amounts written the Hindi way: "50 hazaar", "पांच लाख रुपये".
        spoken = [value for value in amounts_in(relief) or amounts_in(description) if value not in rates]
        return format_inr(spoken[0]) if len(spoken) == 1 else ""
    if len(by_value) != 1:
        return ""
    amount = next(iter(by_value.values()))
    return "Rs. " + re.sub(r"^(?:Rs\.?|INR|₹)\s*", "", amount.strip(), flags=re.IGNORECASE)


class NLPPipeline:
    def __init__(self):
        self.nlp = None
        self.preprocessor = None
        self.ner = None
        self.classifier = None
        self.generator = None
        self.retriever = None
        self._loaded = False
        # Set when load() has finished (successfully or not) so callers can wait for it.
        self._ready = asyncio.Event()

    async def load(self):
        """
        Load all components. Each heavy, synchronous load call is run in a worker
        thread via asyncio.to_thread so the model-loading window doesn't block the
        event loop (which would otherwise stall startup health checks).
        """
        logger.info("Loading NLP pipeline components...")
        try:
            await self._load_components()
        except Exception:
            logger.exception(
                "NLP pipeline failed to load; drafting is unavailable until restart."
            )
        finally:
            self._ready.set()

    async def _load_components(self):
        try:
            self.nlp = await asyncio.to_thread(spacy.load, settings.SPACY_MODEL)
        except Exception as e:
            logger.warning(
                f"Could not load spacy model {settings.SPACY_MODEL}: {e}. "
                "Using a minimal fallback (no entity extraction) - run: python -m spacy download "
                f"{settings.SPACY_MODEL}"
            )
            self.nlp = MockNLP()

        self.preprocessor = LegalTextPreprocessor(self.nlp)
        self.ner = LegalNERExtractor(self.nlp)

        self.classifier = CaseClassifier()
        try:
            await self.classifier.load()
        except Exception as e:
            logger.warning(f"Failed to load classifier: {e}")

        # The local model inside it is loaded on first use.
        self.generator = LegalDraftGenerator()

        # RAG (ChromaDB + embeddings) is heavy: it is created now but only *loaded* on
        # first use, unless RAG_EAGER_LOAD=true.
        self.retriever = LegalRAGRetriever()
        if settings.ENABLE_RAG and settings.RAG_EAGER_LOAD:
            try:
                await asyncio.to_thread(self.retriever.ensure_loaded)
            except Exception as e:
                logger.warning(f"Failed to load retriever: {e}")
        elif not settings.ENABLE_RAG:
            logger.info("RAG disabled (ENABLE_RAG=false).")
        else:
            logger.info("RAG will load on first use.")

        self._loaded = True
        logger.info("NLP pipeline loaded (some components might be using fallbacks).")

    async def wait_until_loaded(self, timeout: Optional[float] = 300.0) -> bool:
        """Wait for load() to finish. A draft submitted right after startup waits instead of failing."""
        if not self._ready.is_set():
            try:
                await asyncio.wait_for(self._ready.wait(), timeout)
            except asyncio.TimeoutError:
                pass
        return self._loaded

    def _extract_entities(self, text: str, doc=None) -> Dict:
        """Entities of the facts, whatever language they are written in."""
        cleaned = self.preprocessor.clean_text(text)
        doc = doc if doc is not None else self.nlp(cleaned)
        entities = self.ner.extract(cleaned, doc)
        if detect_language(text) != "en":
            # The English model labels random Hindi words as names. Use only what the text says outright.
            entities["persons"] = [name for name in named_parties(text) if name]
            entities["organizations"] = []
            entities["locations"] = []
        entities["money"] = entities["money"] or [format_inr(value) for value in amounts_in(text)]
        return entities

    def _build_generation_context(
        self,
        case_input: Dict,
        preprocessed: Dict,
        entities: Dict,
        classification: Dict,
        rag_context: str = "",
    ) -> Dict:
        """Everything the generator may use.

        What the user entered always wins over what was detected in the text. Unknown facts stay
        empty: the generator writes a [TO BE CONFIRMED: ...] marker for them.
        """
        description = preprocessed["original"]
        # spaCy takes "01/08/2023" for a place now and then.
        locations = [place for place in entities.get("locations", []) if not re.search(r"\d", place)]
        courts = entities.get("courts", [])
        court, place = _split_jurisdiction(case_input.get("jurisdiction"))
        petitioner = case_input.get("petitioner_name") or ""
        respondent = case_input.get("respondent_name") or ""
        stated_petitioner, stated_respondent = named_parties(description)
        petitioner = petitioner or stated_petitioner or ""
        respondent = respondent or stated_respondent or ""
        parties_guessed = bool(case_input.get("parties_guessed"))
        if not (petitioner and respondent):
            told_petitioner, told_respondent = sides(description)
            if not petitioner and told_petitioner and told_petitioner != respondent:
                petitioner, parties_guessed = told_petitioner, True
            if not respondent and told_respondent and told_respondent != petitioner:
                respondent, parties_guessed = told_respondent, True
        relief = case_input.get("relief_sought") or ""

        return {
            "case_type": classification["case_type"],
            "petitioner_name": petitioner,
            "respondent_name": respondent,
            # True when the text does not say outright who is on which side.
            "parties_guessed": parties_guessed,
            "court": court or (courts[0] if courts else ""),
            "location": place or (locations[0] if locations else ""),
            # Not "cleaned": that strips line breaks and every non-ASCII letter (all Hindi text).
            "description": description,
            "statutes": _merge_statutes(
                case_input.get("sections_alleged"),
                entities.get("statutes", []) + preprocessed.get("legal_sections", []),
            ),
            "dates": entities.get("dates", []),
            "incident_date": case_input.get("incident_date") or _event_date(description),
            "relief_sought": relief,
            "amount": _claim_amount(relief, entities.get("money", []), description),
            "money": entities.get("money", []),
            "rag_context": rag_context,
            "language": case_input.get("draft_language") or "en",
            "engine": case_input.get("engine") or EngineChoice(),
        }

    def _rag_enabled(self) -> bool:
        return bool(
            self.retriever and settings.ENABLE_RAG and not self.retriever.unavailable
        )

    def _retrieve_precedents(self, query: str, case_type: str, top_k: int) -> str:
        """Sync helper: runs in a thread via asyncio.to_thread (the first call loads RAG)."""
        if not self.retriever.ensure_loaded():
            return ""
        precedents = self.retriever.retrieve(
            query=query, case_type=case_type, top_k=top_k
        )
        if precedents:
            logger.info(f"RAG found {len(precedents)} relevant precedents.")
        else:
            logger.info("RAG found no relevant precedents, using base generation.")
        return self.retriever.format_context(precedents)

    def _classify(self, text: str) -> Dict:
        # The classifier only knows English legal words; the gloss adds them for Hindi/Hinglish text.
        return self.classifier.classify(with_gloss(text))

    async def process(self, case_input: Dict) -> Dict:
        """Draft a case. `case_input` holds the Case columns plus `engine` (an EngineChoice)."""
        if not self._loaded and not await self.wait_until_loaded():
            raise RuntimeError("NLP pipeline not loaded.")

        text = case_input.get("case_description", "")
        if not text:
            raise ValueError("case_description is required.")

        # All stages below are CPU-bound and synchronous (spaCy, transformer/keyword
        # classification, embedding + ChromaDB query). They run via asyncio.to_thread so a
        # single case being drafted doesn't stall the event loop for every other request.

        # Stage 1: Preprocess + NER share a single spaCy parse of the cleaned text.
        logger.info("Stage 1: Preprocessing text and extracting entities...")
        doc = await asyncio.to_thread(self.nlp, self.preprocessor.clean_text(text))
        preprocessed = await asyncio.to_thread(self.preprocessor.preprocess, text, doc)
        entities = await asyncio.to_thread(self._extract_entities, text, doc)

        # Stage 2: Classify
        logger.info("Stage 2: Classifying case type...")
        if case_input.get("case_type"):
            # Picked in the case form (or settled by an earlier run): do not second-guess it.
            classification = {
                "case_type": case_input["case_type"],
                "confidence": case_input.get("case_type_confidence") or 1.0,
                "probabilities": {},
                "method": "given",
            }
        else:
            classification = await asyncio.to_thread(self._classify, text)

        # Stage 3: RAG Retrieval
        rag_context = await self._law_notes(text, classification["case_type"], 3)

        # Stage 4: Draft
        logger.info("Stage 4: Generating legal draft...")
        context = self._build_generation_context(case_input, preprocessed, entities, classification, rag_context)
        draft = await self.generator.generate_draft(context)

        return {
            "preprocessed": preprocessed,
            "entities": entities,
            "classification": classification,
            "context": context,
            "draft": draft,
            "rag_precedents_used": bool(rag_context),
        }

    async def _law_notes(self, text: str, case_type: str, top_k: int) -> str:
        if not self._rag_enabled():
            return ""
        logger.info("Stage 3: Retrieving law notes...")
        return await asyncio.to_thread(self._retrieve_precedents, f"{case_type} {text[:500]}", case_type, top_k)

    async def regenerate_section(
        self,
        section: str,
        case_input: Dict,
        entities: Dict,
        classification: Dict,
        current_text: str = "",
        instruction: str = "",
    ) -> SectionResult:
        if not self._loaded and not await self.wait_until_loaded():
            raise RuntimeError("NLP pipeline not loaded.")

        description = case_input.get("case_description", "")
        preprocessed = await asyncio.to_thread(self.preprocessor.preprocess, description)
        rag_context = await self._law_notes(description, classification.get("case_type") or "", 2)
        context = self._build_generation_context(case_input, preprocessed, entities, classification, rag_context)
        return await self.generator.regenerate_section(section, context, current_text, instruction)

    def add_legal_document(
        self, doc_id: str, text: str, case_type: str, topic: str = ""
    ) -> bool:
        """Add a new legal document to the RAG knowledge base (blocking). False if RAG is unavailable."""
        if not self.retriever:
            return False
        added = self.retriever.add_document(doc_id, text, case_type, topic)
        if added:
            logger.info(f"Added document {doc_id} to RAG knowledge base.")
        return added


# Global pipeline instance for worker access
_nlp_pipeline_instance: NLPPipeline | None = None


async def get_nlp() -> NLPPipeline:
    """Get or create the global NLP pipeline instance."""
    global _nlp_pipeline_instance
    if _nlp_pipeline_instance is None:
        _nlp_pipeline_instance = NLPPipeline()
        await _nlp_pipeline_instance.load()
    return _nlp_pipeline_instance


def set_nlp(pipeline: NLPPipeline) -> None:
    """Share the API's pipeline with background work in the same process, instead of loading a second one."""
    global _nlp_pipeline_instance
    _nlp_pipeline_instance = pipeline
