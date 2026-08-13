"""
AI-Based Answer Evaluation Engine (v2 — Upgraded)
Features:
 - Sentence Transformers (BERT) for semantic similarity
 - Keyword matching & concept coverage
 - Feedforward Neural Network scoring layer
 - Structured blueprint matching (definition, applications, etc.)
 - Diagram detection & logical evaluation
 - Strict mode enforcement (0 marks for wrong answers)
"""

import os
os.environ["HF_HOME"] = r"D:\DL-pro\.hf_cache"
os.environ["TRANSFORMERS_CACHE"] = r"D:\DL-pro\.hf_cache"

import numpy as np
import re
import torch
import torch.nn as nn
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity as sklearn_cosine_similarity

# ============================================================
# Evaluation Mode Configurations (v2 — stricter)
# ============================================================
MODE_CONFIGS = {
    'easy': {
        'semantic_weight': 0.45, 'keyword_weight': 0.15,
        'concept_weight': 0.20, 'length_weight': 0.10, 'nn_weight': 0.10,
        'bonus_pct': 10, 'partial_credit_factor': 1.0,
        'similarity_threshold': 0.35, 'zero_cutoff': 20,
    },
    'medium': {
        'semantic_weight': 0.40, 'keyword_weight': 0.20,
        'concept_weight': 0.20, 'length_weight': 0.05, 'nn_weight': 0.15,
        'bonus_pct': 0, 'partial_credit_factor': 1.0,
        'similarity_threshold': 0.45, 'zero_cutoff': 20,
    },
    'tough': {
        'semantic_weight': 0.30, 'keyword_weight': 0.25,
        'concept_weight': 0.25, 'length_weight': 0.05, 'nn_weight': 0.15,
        'bonus_pct': -10, 'partial_credit_factor': 1.0,
        'similarity_threshold': 0.55, 'zero_cutoff': 20,
    },
    'lenient': {
        'semantic_weight': 0.50, 'keyword_weight': 0.10,
        'concept_weight': 0.15, 'length_weight': 0.10, 'nn_weight': 0.15,
        'bonus_pct': 15, 'partial_credit_factor': 1.0,
        'similarity_threshold': 0.30, 'zero_cutoff': 20,
    }
}

STOPWORDS = set([
    'i','me','my','myself','we','our','ours','ourselves','you','your','yours',
    'yourself','yourselves','he','him','his','himself','she','her','hers','herself',
    'it','its','itself','they','them','their','theirs','themselves','what','which',
    'who','whom','this','that','these','those','am','is','are','was','were','be',
    'been','being','have','has','had','having','do','does','did','doing','a','an',
    'the','and','but','if','or','because','as','until','while','of','at','by',
    'for','with','about','against','between','through','during','before','after',
    'above','below','to','from','up','down','in','out','on','off','over','under',
    'again','further','then','once','here','there','when','where','why','how',
    'all','both','each','few','more','most','other','some','such','no','nor','not',
    'only','own','same','so','than','too','very','s','t','can','will','just','don',
    'should','now','also','could','would','may','might','shall','must','need',
    'used','using','use','uses',
])



# Blueprint component patterns for structured answers
BLUEPRINT_PATTERNS = {
    'definition': [r'\bdefin(e|ition|ing)\b', r'\bwhat is\b', r'\bmean(s|ing)\b', r'\brefer(s)? to\b'],
    'explanation': [r'\bexplain\b', r'\bdescri(be|ption)\b', r'\belaborat(e|ion)\b', r'\bdiscuss\b'],
    'examples': [r'\bexample(s)?\b', r'\binstance(s)?\b', r'\bsuch as\b', r'\bfor example\b', r'\be\.g\.\b'],
    'advantages': [r'\badvantage(s)?\b', r'\bbenefit(s)?\b', r'\bpro(s)?\b', r'\bmerit(s)?\b', r'\bstrength(s)?\b'],
    'disadvantages': [r'\bdisadvantage(s)?\b', r'\bdrawback(s)?\b', r'\bcon(s)?\b', r'\blimitation(s)?\b', r'\bweakness(es)?\b'],
    'applications': [r'\bapplication(s)?\b', r'\buse(s|d)?\s*(in|for|of)\b', r'\bappl(y|ied)\b', r'\breal[\s-]?world\b'],
    'types': [r'\btype(s)?\b', r'\bkind(s)?\b', r'\bclassif(y|ication)\b', r'\bcategor(y|ies)\b', r'\bvariet(y|ies)\b'],
    'features': [r'\bfeature(s)?\b', r'\bcharacteristic(s)?\b', r'\bpropert(y|ies)\b', r'\battribute(s)?\b'],
    'comparison': [r'\bcompar(e|ison)\b', r'\bdifferen(ce|t|tiate)\b', r'\bvs\.?\b', r'\bversus\b', r'\bcontrast\b'],
    'diagram': [r'\bdiagram\b', r'\bdraw\b', r'\bsketch\b', r'\bfigure\b', r'\bflowchart\b', r'\billustrat(e|ion)\b'],
    'formula': [r'\bformula\b', r'\bequation\b', r'\bexpression\b', r'\bcalculat(e|ion)\b'],
    'steps': [r'\bstep(s)?\b', r'\bprocess\b', r'\bprocedure\b', r'\bstage(s)?\b', r'\bphase(s)?\b', r'\bworkflow\b'],
}


# ============================================================
# Feedforward Neural Network Scoring Layer
# ============================================================
class ScoringNetwork(nn.Module):
    """Feedforward Neural Network for calibrating answer scores."""
    def __init__(self):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(4, 32), nn.ReLU(), nn.Dropout(0.1),
            nn.Linear(32, 16), nn.ReLU(), nn.Dropout(0.1),
            nn.Linear(16, 8), nn.ReLU(),
            nn.Linear(8, 1), nn.Sigmoid()
        )

    def forward(self, x):
        return self.network(x) * 100

    def predict(self, features):
        self.eval()
        with torch.no_grad():
            x = torch.FloatTensor(features).unsqueeze(0)
            return self.forward(x).item()


def _generate_training_data(n_samples=500):
    np.random.seed(42)
    patterns = [
        ([0.95,0.95,0.95,0.95], 97), ([0.90,0.90,0.90,0.90], 92),
        ([0.85,0.85,0.85,0.85], 87), ([0.80,0.75,0.80,0.80], 78),
        ([0.75,0.70,0.75,0.75], 73), ([0.70,0.65,0.70,0.70], 68),
        ([0.60,0.55,0.60,0.60], 55), ([0.50,0.45,0.50,0.50], 45),
        ([0.40,0.35,0.40,0.40], 35), ([0.30,0.25,0.30,0.30], 25),
        ([0.20,0.15,0.20,0.20], 15), ([0.10,0.10,0.10,0.10], 5),
        ([0.85,0.30,0.70,0.80], 68), ([0.80,0.25,0.60,0.75], 60),
        ([0.30,0.85,0.40,0.90], 42), ([0.25,0.80,0.35,0.85], 38),
        ([0.50,0.60,0.80,0.70], 58), ([0.70,0.50,0.40,0.20], 38),
        ([0.80,0.70,0.50,0.30], 50), ([0.05,0.05,0.05,0.05], 2),
        ([0.00,0.00,0.00,0.00], 0),
    ]
    X, y = [], []
    for features, target in patterns:
        for _ in range(n_samples // len(patterns)):
            noise = np.random.normal(0, 0.05, 4)
            noisy_f = np.clip(np.array(features) + noise, 0, 1).tolist()
            noisy_t = max(0, min(100, target + np.random.normal(0, 3)))
            X.append(noisy_f)
            y.append(noisy_t)
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32)


# ============================================================
# Main Evaluator Class (v2)
# ============================================================
class AnswerEvaluator:
    def __init__(self, status_callback=None):
        self._embedding_cache = {}
        if status_callback: status_callback("loading", 20, "Loading Sentence Transformer model...")
        print("[1/3] Loading Sentence Transformer model (all-MiniLM-L6-v2)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        if status_callback: status_callback("loading", 60, "Loading or training scoring network...")
        print("[2/3] Model loaded! Loading/Training scoring neural network...")
        self.scoring_network = ScoringNetwork()
        self._train_scoring_network()
        
        if status_callback: status_callback("ready", 100, "System ready!")
        print("[3/3] System ready!")

    def _train_scoring_network(self, epochs=100, lr=0.001):
        weights_path = os.path.join(os.path.dirname(__file__), 'scoring_network.pth')
        if os.path.exists(weights_path):
            print("   Loading cached scoring network weights...")
            try:
                self.scoring_network.load_state_dict(torch.load(weights_path, map_location=torch.device('cpu')))
                self.scoring_network.eval()
                return
            except Exception as e:
                print(f"   Failed to load cached weights: {e}. Retraining...")
                
        print("   Training scoring network from scratch...")
        X, y = _generate_training_data()
        X_t, y_t = torch.FloatTensor(X), torch.FloatTensor(y).unsqueeze(1)
        optimizer = torch.optim.Adam(self.scoring_network.parameters(), lr=lr)
        criterion = nn.MSELoss()
        self.scoring_network.train()
        for _ in range(epochs):
            optimizer.zero_grad()
            loss = criterion(self.scoring_network(X_t), y_t)
            loss.backward()
            optimizer.step()
            
        # Save trained weights to disk
        torch.save(self.scoring_network.state_dict(), weights_path)
        self.scoring_network.eval()
        print(f"   Scoring network trained and saved to {weights_path}. Final loss: {loss.item():.4f}")

    # ---- Core NLP methods (unchanged) ----

    def _extract_keywords(self, text):
        words = re.findall(r'\b[a-zA-Z]{2,}\b', text.lower())
        return set(w for w in words if w not in STOPWORDS)

    def _batch_encode(self, texts):
        if not hasattr(self, '_embedding_cache'):
            self._embedding_cache = {}
        if len(self._embedding_cache) > 5000:
            self._embedding_cache.clear()
            
        uncached = [t for t in texts if t not in self._embedding_cache]
        if uncached:
            embs = self.model.encode(uncached)
            for t, e in zip(uncached, embs):
                self._embedding_cache[t] = e
                
        return np.array([self._embedding_cache[t] for t in texts])

    def _semantic_similarity(self, text1, text2):
        if not text1.strip() or not text2.strip():
            return 0.0
        embs = self._batch_encode([text1, text2])
        sim = sklearn_cosine_similarity([embs[0]], [embs[1]])[0][0]
        return float(max(0, sim))

    def _keyword_similarity(self, answer_key, student_answer):
        kk = self._extract_keywords(answer_key)
        sk = self._extract_keywords(student_answer)
        if not kk:
            return 1.0 if not sk else 0.5
        return len(kk & sk) / len(kk)

    def _concept_coverage(self, answer_key, student_answer):
        """
        Vector Retrieval-Augmented Generation (RAG) Architecture.
        Chunks the management Key into a Vector Index, and runs queries.
        """
        kb_chunks = self._split_sentences(answer_key)
        query_chunks = self._split_sentences(student_answer)
        if not kb_chunks: return 1.0
        if not query_chunks: return 0.0
        
        # Compile Knowledge Base Index
        kb_embeddings = self._batch_encode(kb_chunks)
        query_embeddings = self._batch_encode(query_chunks)
        
        # Run Matrix Retrieval Search
        sim_matrix = sklearn_cosine_similarity(query_embeddings, kb_embeddings)
        
        # Retrieve the Top-1 match from the student query space for each Knowledge Base concept
        kb_coverage_results = np.max(sim_matrix, axis=0)
        
        covered_score = 0.0
        for score in kb_coverage_results:
            if score >= 0.55: # High-confidence precise context retrieval
                covered_score += score
            elif score >= 0.35: # Partial contextual retrieval match
                covered_score += score * 0.6
                
        return float(min(1.0, covered_score / len(kb_chunks)))

    def _split_sentences(self, text):
        sents = re.split(r'[.!?]+', text)
        sents = [s.strip() for s in sents if len(s.strip()) > 10]
        return sents if sents else ([text.strip()] if text.strip() else [])

    def _length_ratio(self, answer_key, student_answer):
        kl = max(len(answer_key.split()), 1)
        sl = len(student_answer.split())
        ratio = sl / kl
        return max(0, 1.0 - (ratio - 1.5) * 0.3) if ratio > 1.5 else min(1.0, ratio)



    # ---- NEW: Structured Blueprint Matching ----

    def _extract_blueprint(self, answer_key):
        """
        Detect which structural components the answer key requires.
        Returns dict: { component_name: True/False }
        """
        text_lower = answer_key.lower()
        blueprint = {}
        for component, patterns in BLUEPRINT_PATTERNS.items():
            found = False
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    found = True
                    break
            if found:
                blueprint[component] = True
        return blueprint

    def _evaluate_blueprint(self, answer_key, student_answer):
        """
        Check student answer against the blueprint components.
        Returns:
          - covered_components: list of matched component names
          - missing_components: list of missing component names
          - blueprint_score: float 0-1
        """
        blueprint = self._extract_blueprint(answer_key)
        if not blueprint:
            return [], [], 1.0  # no structure detected, skip

        covered = []
        missing = []
        student_lower = student_answer.lower()

        for component in blueprint:
            component_found = False
            for pattern in BLUEPRINT_PATTERNS.get(component, []):
                if re.search(pattern, student_lower):
                    component_found = True
                    break
            # Also do a semantic check for that component
            if not component_found:
                # Check if the student's text semantically covers this component
                sim = self._semantic_similarity(component, student_answer)
                if sim >= 0.35:
                    component_found = True

            if component_found:
                covered.append(component)
            else:
                missing.append(component)

        total = len(blueprint)
        score = len(covered) / total if total > 0 else 1.0
        return covered, missing, score

    # ---- NEW: Strict feedback generator ----

    def _generate_feedback(self, semantic, keyword, concept, accuracy,
                           covered_components=None, missing_components=None):
        parts = []
        if accuracy >= 90:
            parts.append("Excellent answer! Comprehensive and accurate.")
        elif accuracy >= 75:
            parts.append("Good answer with strong understanding.")
        elif accuracy >= 60:
            parts.append("Decent answer but could be improved.")
        elif accuracy >= 40:
            parts.append("Partially correct. Needs more detail.")
        elif accuracy >= 20:
            parts.append("Weak answer. Missing key concepts.")
        else:
            parts.append("Very poor or unrelated answer. Needs significant improvement.")

        if semantic >= 0.8:
            parts.append("Strong semantic understanding.")
        elif semantic < 0.4:
            parts.append("Meaning doesn't match expected answer.")
        if keyword < 0.4:
            parts.append("Missing important keywords.")
        elif keyword >= 0.8:
            parts.append("Good use of terminology.")
        if concept < 0.5:
            parts.append("Key concepts not covered.")
        elif concept >= 0.8:
            parts.append("Good concept coverage.")

        return " ".join(parts)

    def _get_grade(self, acc):
        if acc >= 95: return 'A+'
        if acc >= 90: return 'A'
        if acc >= 85: return 'A-'
        if acc >= 80: return 'B+'
        if acc >= 75: return 'B'
        if acc >= 70: return 'B-'
        if acc >= 65: return 'C+'
        if acc >= 60: return 'C'
        if acc >= 55: return 'C-'
        if acc >= 50: return 'D+'
        if acc >= 45: return 'D'
        if acc >= 40: return 'D-'
        return 'F'

    # ---- Main evaluation (v2) ----

    def evaluate_single(self, answer_key, student_answer, mode='medium', max_marks=10):
        empty_result = lambda msg: {
            'accuracy': 0, 'marks_awarded': 0, 'max_marks': max_marks,
            'semantic_score': 0, 'keyword_score': 0, 'concept_score': 0,
            'nn_score': 0, 'feedback': msg,
            'covered_components': [], 'missing_components': [],
            'extracted_student_answer': student_answer or '',
            'extracted_key_answer': answer_key or '',
        }

        if not student_answer or not student_answer.strip():
            return empty_result("No answer provided.")
        if not answer_key or not answer_key.strip():
            return empty_result("No answer key provided.")

        cfg = MODE_CONFIGS.get(mode, MODE_CONFIGS['medium'])

        # Core NLP scores
        sem = self._semantic_similarity(answer_key, student_answer)
        kw = self._keyword_similarity(answer_key, student_answer)
        con = self._concept_coverage(answer_key, student_answer)
        lr = self._length_ratio(answer_key, student_answer)
        nn_s = self.scoring_network.predict([sem, kw, con, lr])

        # Weighted base score
        base_score = (
            cfg['semantic_weight'] * sem * 100 +
            cfg['keyword_weight'] * kw * 100 +
            cfg['concept_weight'] * con * 100 +
            cfg['length_weight'] * lr * 100 +
            cfg['nn_weight'] * nn_s
        )

        # Blueprint evaluation
        covered_components, missing_components, blueprint_score = \
            self._evaluate_blueprint(answer_key, student_answer)

        # Apply blueprint influence (if blueprint was detected)
        if covered_components or missing_components:
            base_score = base_score * 0.6 + blueprint_score * 100 * 0.4

        # Apply mode bonus/penalty (percentage-based, not flat)
        accuracy = base_score * (1 + cfg['bonus_pct'] / 100)
        accuracy = max(0, min(100, accuracy))

        # STRICT RULE: if accuracy < 20%, force 0 marks in ALL modes
        if accuracy < cfg['zero_cutoff']:
            accuracy = 0.0

        # Calculate marks
        marks = round((accuracy / 100) * max_marks * 4) / 4  # round to 0.25

        feedback = self._generate_feedback(
            sem, kw, con, accuracy,
            covered_components, missing_components
        )

        return {
            'accuracy': round(accuracy, 1),
            'marks_awarded': marks,
            'max_marks': max_marks,
            'semantic_score': round(sem * 100, 1),
            'keyword_score': round(kw * 100, 1),
            'concept_score': round(con * 100, 1),
            'nn_score': round(nn_s, 1),
            'feedback': feedback,
            'covered_components': covered_components,
            'missing_components': missing_components,
            'extracted_student_answer': student_answer.strip(),
            'extracted_key_answer': answer_key.strip(),
        }

    def evaluate_batch(self, questions, mode='medium'):
        results = []
        for q in questions:
            r = self.evaluate_single(
                q['answer_key'], q['student_answer'],
                mode, q.get('max_marks', 10)
            )
            r['question_number'] = q.get('question_number', len(results) + 1)
            r['question_text'] = q.get('question_text', f"Question {r['question_number']}")
            results.append(r)
        total = sum(r['marks_awarded'] for r in results)
        max_t = sum(r['max_marks'] for r in results)
        oa = (total / max_t * 100) if max_t > 0 else 0
        return {
            'results': results,
            'summary': {
                'total_marks': round(total, 2), 'max_total_marks': max_t,
                'overall_accuracy': round(oa, 1), 'grade': self._get_grade(oa),
                'evaluation_mode': mode, 'total_questions': len(results)
            }
        }
