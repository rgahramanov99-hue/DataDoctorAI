"""crm_cleaner.py

Core library to: load CRM CSVs, detect duplicates, score data quality,
suggest AI-based fixes (via OpenAI if API key present), merge duplicates, and
export cleaned datasets.

Refactored as a proper Python package for DataDoctor.AI API.
"""
from __future__ import annotations
import os
import re
import json
from typing import List, Tuple, Dict, Any, Optional
import pandas as pd
from dotenv import load_dotenv

# ANN / embeddings
try:
    from annoy import AnnoyIndex
except Exception:
    AnnoyIndex = None

_has_sentence_transformers = False
try:
    from sentence_transformers import SentenceTransformer
    _has_sentence_transformers = True
except Exception:
    _has_sentence_transformers = False

# Try to use rapidfuzz (faster). Fall back to fuzzywuzzy if necessary.
try:
    from rapidfuzz import fuzz
except Exception:
    try:
        from fuzzywuzzy import fuzz  # type: ignore
    except Exception:
        raise ImportError(
            "Please install 'rapidfuzz' or 'fuzzywuzzy' (and python-Levenshtein)"
        )

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
USE_OPENAI = bool(OPENAI_API_KEY)

if USE_OPENAI:
    try:
        import openai
        openai.api_key = OPENAI_API_KEY
    except Exception:
        # If openai import fails, keep USE_OPENAI False and fallback to heuristics
        USE_OPENAI = False


EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"\b\+?\d[\d\s\-().]{6,}\d\b")


class CRMCleaner:
    """Main class for CRM data cleaning operations."""

    def __init__(self, openai_api_key: Optional[str] = None):
        """Initialize CRM Cleaner.

        Args:
            openai_api_key: Optional OpenAI API key for AI-powered suggestions
        """
        self.openai_api_key = openai_api_key or OPENAI_API_KEY
        self.use_openai = bool(self.openai_api_key)

        if self.use_openai and self.openai_api_key:
            try:
                import openai
                openai.api_key = self.openai_api_key
            except Exception:
                self.use_openai = False

    def load_csv(self, path: str) -> pd.DataFrame:
        """Load CSV into pandas DataFrame with basic normalization of column names."""
        df = pd.read_csv(path, dtype=str).fillna("")
        # normalize column names
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
        return df

    def _row_to_text(self, row: pd.Series, fields: List[str]) -> str:
        return " | ".join([f"{f}:{row.get(f, '')}" for f in fields])

    def find_duplicates(
        self, df: pd.DataFrame, fields: List[str] = None, threshold: int = 85
    ) -> List[Tuple[int, int, int]]:
        """Find likely duplicate pairs using fuzzy matching on concatenated fields.

        Returns a list of tuples: (index_i, index_j, score)
        """
        if fields is None:
            # guess useful fields
            candidate_fields = [c for c in ["name", "first_name", "last_name", "email", "company"] if c in df.columns]
            fields = candidate_fields or list(df.columns[:3])

        texts = df.apply(lambda r: self._row_to_text(r, fields), axis=1).tolist()
        dup_pairs: List[Tuple[int, int, int]] = []
        n = len(texts)
        for i in range(n):
            for j in range(i + 1, n):
                score = int(fuzz.token_set_ratio(texts[i], texts[j]))
                if score >= threshold:
                    dup_pairs.append((i, j, score))
        return dup_pairs

    def _normalize_email(self, email: str) -> str:
        email = (email or "")
        email = email.strip().lower()
        return email

    def _normalize_phone(self, phone: str) -> str:
        phone = (phone or "")
        # keep digits only
        digits = re.sub(r"\D+", "", phone)
        return digits

    def _name_block_key(self, name: str) -> str:
        name = (name or "").lower()
        # take first two tokens and first 4 chars of each, sorted
        parts = re.findall(r"[a-z]{2,}", name)
        if not parts:
            return ""
        tokens = [p[:4] for p in parts[:2]]
        return "_".join(sorted(tokens))

    def optimized_find_duplicates(
        self,
        df: pd.DataFrame,
        fields: List[str] = None,
        threshold: int = 85,
        max_block_size: int = 200,
    ) -> List[Tuple[int, int, int]]:
        """Faster duplicate detection using blocking keys to avoid full O(n^2).

        Strategy:
        - Build blocks by email domain, normalized phone suffix, and name key
        - For each block, only compare rows inside the block
        - Avoid comparing pairs multiple times by tracking seen pairs
        - If a block is excessively large (>max_block_size) skip it to avoid degenerate cases
        """
        # decide fields used to form text for fuzzy comparison
        if fields is None:
            candidate_fields = [c for c in ["name", "first_name", "last_name", "email", "company"] if c in df.columns]
            fields = candidate_fields or list(df.columns[:3])

        n = len(df)
        # precompute block keys
        email_domains = []
        phone_keys = []
        name_keys = []

        for _, row in df.iterrows():
            email = self._normalize_email(str(row.get("email", "")))
            domain = email.split("@")[-1] if "@" in email else ""
            email_domains.append(domain)

            phone = self._normalize_phone(str(row.get("phone", "")))
            # use last 7 digits of phone as a block key
            phone_keys.append(phone[-7:] if phone else "")

            name = str(row.get("name", "")) or (str(row.get("first_name", "")) + " " + str(row.get("last_name", "")))
            name_keys.append(self._name_block_key(name))

        # build blocks
        blocks: Dict[str, List[int]] = {}

        def add_block(key: str, idx: int):
            if not key:
                return
            blocks.setdefault(key, []).append(idx)

        for idx in range(n):
            # multiple blocking strategies
            add_block(f"email_domain:{email_domains[idx]}", idx)
            add_block(f"phone:{phone_keys[idx]}", idx)
            add_block(f"name_key:{name_keys[idx]}", idx)

        texts = df.apply(lambda r: self._row_to_text(r, fields), axis=1).tolist()
        dup_pairs: List[Tuple[int, int, int]] = []
        seen = set()

        for key, idxs in blocks.items():
            if len(idxs) <= 1:
                continue
            if len(idxs) > max_block_size:
                # skip too-large block to avoid O(n^2) blowup on bad keys
                continue
            for i_pos in range(len(idxs)):
                for j_pos in range(i_pos + 1, len(idxs)):
                    i = idxs[i_pos]
                    j = idxs[j_pos]
                    pair = (min(i, j), max(i, j))
                    if pair in seen:
                        continue
                    seen.add(pair)
                    score = int(fuzz.token_set_ratio(texts[i], texts[j]))
                    if score >= threshold:
                        dup_pairs.append((i, j, score))

        return dup_pairs

    def compute_quality_scores(self, df: pd.DataFrame, important_fields: List[str] = None) -> pd.DataFrame:
        """Compute a simple data health score per row.

        Scores are 0-100. Components:
          - completeness: percent of important fields that are non-empty
          - uniqueness: based on max similarity to other rows (higher similarity -> lower uniqueness)
          - consistency: phone/email format heuristics
        """
        df = df.copy()
        if important_fields is None:
            important_fields = [c for c in ["name", "email", "phone", "company"] if c in df.columns]

        texts = df.apply(lambda r: self._row_to_text(r, important_fields), axis=1).tolist()
        n = len(texts)

        completeness = []
        uniqueness = []
        consistency = []

        for i, row in df.iterrows():
            # completeness
            nonempty = sum(1 for f in important_fields if str(row.get(f, "")).strip())
            comp_score = int(100 * nonempty / (len(important_fields) or 1))
            completeness.append(comp_score)

            # uniqueness (1 - max similarity to others)
            max_sim = 0
            for j in range(n):
                if i == j:
                    continue
                s = int(fuzz.token_set_ratio(texts[i], texts[j]))
                if s > max_sim:
                    max_sim = s
            uniq_score = max(0, 100 - max_sim)
            uniqueness.append(uniq_score)

            # consistency: email format + phone format
            email = str(row.get("email", ""))
            phone = str(row.get("phone", ""))
            email_ok = 100 if EMAIL_RE.search(email) else 0
            phone_ok = 100 if PHONE_RE.search(phone) else 0
            cons_score = int((email_ok * 0.6) + (phone_ok * 0.4))
            consistency.append(cons_score)

        df["_completeness"] = completeness
        df["_uniqueness"] = uniqueness
        df["_consistency"] = consistency
        df["data_health_score"] = ((df["_completeness"] + df["_uniqueness"] + df["_consistency"]) / 3).round(0).astype(int)
        df["data_health_status"] = df["data_health_score"].apply(lambda s: "clean" if s >= 80 else ("needs_fix" if s >= 50 else "poor"))
        return df

    def suggest_ai_fix(self, row: pd.Series, model: str = "gpt-3.5-turbo") -> Dict[str, Any]:
        """Ask OpenAI to suggest fixes for a single row. Falls back to heuristics if no API key.

        Returns a dict with suggested fields (may include explanation).
        """
        row_dict = {k: (v if str(v).strip() else None) for k, v in row.to_dict().items()}

        if self.use_openai:
            try:
                import openai
                prompt = (
                    "You are a data-cleaning assistant. Given a CSV row represented as JSON,"
                    " suggest corrected/filled fields and a short explanation. Return a JSON object"
                    " with keys 'suggested' (object) and 'explanation' (string).\n\nRow:\n"
                    + json.dumps(row_dict, ensure_ascii=False)
                )

                completion = openai.ChatCompletion.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=400,
                )
                text = completion.choices[0].message.content.strip()
                # Try to locate JSON in reply
                if text.startswith("```"):
                    text = text.split("```", 2)[-1].strip()
                # parse JSON
                try:
                    out = json.loads(text)
                    return out
                except Exception:
                    # best-effort: return heuristic suggestion in 'explanation'
                    return {"suggested": {}, "explanation": text}

            except Exception as e:
                return {"suggested": {}, "explanation": f"openai_error: {e}"}

        # fallback heuristics
        suggested = {}
        explanation_parts = []
        email = row_dict.get("email")
        if not row_dict.get("company") and email:
            domain = email.split("@")[-1] if "@" in email else None
            if domain:
                suggested["company"] = domain.split(".")[0].title()
                explanation_parts.append(f"Guessed company='{suggested['company']}' from email domain {domain}.")

        # Fill missing name from first_name/last_name
        if not row_dict.get("name"):
            fn = row_dict.get("first_name") or row_dict.get("fname")
            ln = row_dict.get("last_name") or row_dict.get("lname")
            if fn or ln:
                suggested["name"] = " ".join([p for p in [fn, ln] if p])
                explanation_parts.append("Merged first/last name into name.")

        if not suggested:
            explanation_parts.append("No heuristic suggestions available.")

        return {"suggested": suggested, "explanation": " ".join(explanation_parts)}

    def merge_pair(self, row_i: pd.Series, row_j: pd.Series) -> Dict[str, Any]:
        """Merge two rows choosing non-empty values and preferring the more complete row."""
        merged = {}
        keys = set(list(row_i.index) + list(row_j.index))
        for k in keys:
            v1 = str(row_i.get(k, "")).strip()
            v2 = str(row_j.get(k, "")).strip()
            if v1 and not v2:
                merged[k] = v1
            elif v2 and not v1:
                merged[k] = v2
            elif v1 and v2:
                # prefer longer (more info) or v1
                merged[k] = v1 if len(v1) >= len(v2) else v2
            else:
                merged[k] = ""
        return merged

    def merge_duplicates(self, df: pd.DataFrame, dup_pairs: List[Tuple[int, int, int]]) -> pd.DataFrame:
        """Merge duplicate pairs into single canonical records.

        Simple strategy: iterate pairs, if both rows still present, merge and drop the second index.
        """
        df = df.copy().reset_index(drop=True)
        dropped = set()
        for i, j, score in dup_pairs:
            if i in dropped or j in dropped:
                continue
            row_i = df.loc[i]
            row_j = df.loc[j]
            merged = self.merge_pair(row_i, row_j)
            df.loc[i] = pd.Series(merged)
            dropped.add(j)

        cleaned = df.drop(index=list(dropped)).reset_index(drop=True)
        return cleaned

    def save_csv(self, df: pd.DataFrame, path: str) -> None:
        df.to_csv(path, index=False)

    def pipeline(
        self,
        input_csv: str,
        output_csv: str = "cleaned_output.csv",
        dedupe_threshold: int = 85,
        fields_for_dedupe: List[str] = None,
        dedupe_method: str = "blocking",  # 'pairwise', 'blocking', or 'embedding'
    ) -> Dict[str, Any]:
        """Run a simple pipeline: load, find duplicates, score, suggest fixes, merge, save."""
        df = self.load_csv(input_csv)

        if dedupe_method == "blocking":
            dup_pairs = self.optimized_find_duplicates(df, fields_for_dedupe, dedupe_threshold)
        elif dedupe_method == "embedding":
            dup_pairs = self.embedding_find_duplicates(df, fields_for_dedupe, dedupe_threshold)
        else:
            dup_pairs = self.find_duplicates(df, fields_for_dedupe, dedupe_threshold)

        scored = self.compute_quality_scores(df)

        # make a column for suggestions (first pass: heuristics or AI)
        suggestions = []
        for _, row in scored.iterrows():
            suggestions.append(self.suggest_ai_fix(row))
        scored["_ai_suggestion"] = suggestions

        merged = self.merge_duplicates(scored, dup_pairs)
        self.save_csv(merged, output_csv)

        return {
            "input_rows": len(df),
            "duplicates_found": len(dup_pairs),
            "output_rows": len(merged),
            "output_path": output_csv
        }

    # -----------------------------
    # Embedding + ANN based dedupe
    # -----------------------------
    def _text_for_embedding(self, row: pd.Series, fields: List[str]) -> str:
        return " | ".join([str(row.get(f, "")) for f in fields])

    def compute_row_embeddings_openai(self, texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
        """Compute embeddings using OpenAI API (if available)."""
        if not self.use_openai:
            raise RuntimeError("OpenAI API key not configured")
        import openai
        # chunking omitted for brevity; this is a simple helper
        res = openai.Embedding.create(input=texts, model=model)
        return [e["embedding"] for e in res["data"]]

    def compute_row_embeddings_local(self, texts: List[str], model_name: str = "all-MiniLM-L6-v2") -> List[List[float]]:
        """Compute embeddings locally using sentence-transformers if available."""
        if not _has_sentence_transformers:
            raise RuntimeError("sentence-transformers not installed")
        model = SentenceTransformer(model_name)
        return model.encode(texts, convert_to_numpy=True).tolist()

    def build_ann_index(self, vectors: List[List[float]], n_trees: int = 10):
        if AnnoyIndex is None:
            raise RuntimeError("annoy not installed")
        dim = len(vectors[0])
        index = AnnoyIndex(dim, "angular")
        for i, v in enumerate(vectors):
            index.add_item(i, v)
        index.build(n_trees)
        return index

    def embedding_find_duplicates(
        self, df: pd.DataFrame, fields: List[str] = None, threshold: int = 85, top_k: int = 5
    ) -> List[Tuple[int, int, int]]:
        """Find duplicates by embedding rows and querying nearest neighbors via Annoy.

        Returns pairs with a pseudo-score (100 * (1 - cosine_distance)). Threshold is applied on this score.
        """
        if fields is None:
            candidate_fields = [c for c in ["name", "first_name", "last_name", "email", "company"] if c in df.columns]
            fields = candidate_fields or list(df.columns[:3])

        texts = [self._text_for_embedding(r, fields) for _, r in df.iterrows()]

        # compute embeddings
        if self.use_openai:
            vectors = self.compute_row_embeddings_openai(texts)
        elif _has_sentence_transformers:
            vectors = self.compute_row_embeddings_local(texts)
        else:
            raise RuntimeError("No embedding provider available; set OPENAI_API_KEY or install sentence-transformers")

        # build ANN index
        index = self.build_ann_index(vectors)

        dup_pairs: List[Tuple[int, int, int]] = []
        seen = set()
        for i, v in enumerate(vectors):
            neighbors = index.get_nns_by_item(i, top_k + 1, include_distances=True)
            ids = neighbors[0]
            dists = neighbors[1]
            for nid, dist in zip(ids[1:], dists[1:]):
                pair = (min(i, nid), max(i, nid))
                if pair in seen:
                    continue
                seen.add(pair)
                # Annoy distance is angular; convert to similarity-like score roughly
                # angular dist in [0,2]; similarity ~ 1 - dist/2
                sim = max(0.0, 1.0 - (dist / 2.0))
                score = int(sim * 100)
                if score >= threshold:
                    dup_pairs.append((i, nid, score))

        return dup_pairs


# Legacy function wrappers for backward compatibility
def load_csv(path: str) -> pd.DataFrame:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.load_csv(path)


def find_duplicates(df: pd.DataFrame, fields: List[str] = None, threshold: int = 85) -> List[Tuple[int, int, int]]:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.find_duplicates(df, fields, threshold)


def optimized_find_duplicates(
    df: pd.DataFrame, fields: List[str] = None, threshold: int = 85, max_block_size: int = 200
) -> List[Tuple[int, int, int]]:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.optimized_find_duplicates(df, fields, threshold, max_block_size)


def compute_quality_scores(df: pd.DataFrame, important_fields: List[str] = None) -> pd.DataFrame:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.compute_quality_scores(df, important_fields)


def suggest_ai_fix(row: pd.Series, model: str = "gpt-3.5-turbo") -> Dict[str, Any]:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.suggest_ai_fix(row, model)


def merge_pair(row_i: pd.Series, row_j: pd.Series) -> Dict[str, Any]:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.merge_pair(row_i, row_j)


def merge_duplicates(df: pd.DataFrame, dup_pairs: List[Tuple[int, int, int]]) -> pd.DataFrame:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.merge_duplicates(df, dup_pairs)


def save_csv(df: pd.DataFrame, path: str) -> None:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.save_csv(df, path)


def pipeline(
    input_csv: str,
    output_csv: str = "cleaned_output.csv",
    dedupe_threshold: int = 85,
    fields_for_dedupe: List[str] = None,
    dedupe_method: str = "blocking",
) -> Dict[str, Any]:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.pipeline(input_csv, output_csv, dedupe_threshold, fields_for_dedupe, dedupe_method)


def embedding_find_duplicates(
    df: pd.DataFrame, fields: List[str] = None, threshold: int = 85, top_k: int = 5
) -> List[Tuple[int, int, int]]:
    """Legacy function wrapper."""
    cleaner = CRMCleaner()
    return cleaner.embedding_find_duplicates(df, fields, threshold, top_k)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="DataDoctor.AI - CRM data cleaner")
    parser.add_argument("input", help="Input CSV file")
    parser.add_argument("-o", "--output", default="cleaned_output.csv")
    parser.add_argument("-t", "--threshold", type=int, default=85)
    args = parser.parse_args()

    res = pipeline(args.input, args.output, args.threshold)
    print("Pipeline result:", res)
