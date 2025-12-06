from flask import Flask, request, jsonify
from llama_cpp import Llama
from difflib import SequenceMatcher
import spacy
import enchant

app = Flask(__name__)

# Load models
llm = Llama(
    model_path="/home/thalavai-manikandan/Desktop/gorse/catagory_rec/model/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf",
    n_ctx=4096,
    temperature=0.2,
    verbose=False
)
nlp = spacy.load("en_core_web_lg")
dict_checker = enchant.Dict("en_US")

# LLaMA prompt for category extraction
FEW_SHOT_PROMPT = """
You are an expert assistant that analyzes user posts and extracts only the 3 most relevant high-level core categories for the content.

Examples:

Post: "I want to buy a formula 1 race car"
Core Categories: sports, car race, statement

Post: "Had an amazing trekking experience in the Himalayas"
Core Categories: travel, adventure, nature

Post: "Struggling to stay productive while working from home"
Core Categories: productivity, work, lifestyle

Now analyze the following:

Post: "{post}"
Core Categories:"""

# Utility functions
def clean_text_list(text_list):
    return [x.strip().lower() for x in text_list if x.strip()]

def correct_spelling(text):
    words = text.split()
    corrected = [
        dict_checker.suggest(word)[0]
        if not dict_checker.check(word) and dict_checker.suggest(word)
        else word
        for word in words
    ]
    return " ".join(corrected)

def extract_nouns_and_proper_nouns(text):
    doc = nlp(text)
    return [token.text.lower() for token in doc if token.pos_ in ("NOUN", "PROPN") and not token.is_stop]

def deduplicate_and_fill(categories, desired_count=3, threshold=0.75):
    final = []
    for cat in categories:
        keep = True
        for i, existing in enumerate(final):
            ratio = SequenceMatcher(None, cat, existing).ratio()
            if ratio >= threshold or cat in existing or existing in cat:
                if len(cat) > len(existing):
                    final[i] = cat
                keep = False
                break
        if keep:
            final.append(cat)
        if len(final) == desired_count:
            break
    for cat in categories:
        if cat not in final:
            final.append(cat)
        if len(final) == desired_count:
            break
    return final[:desired_count]

def get_core_context(post: str) -> list:
    prompt = FEW_SHOT_PROMPT.format(post=post)
    llm.reset()
    output = llm(
        prompt,
        max_tokens=100,
        temperature=0.0,
        top_p=1.0,
        repeat_penalty=1.0,
        stop=["\nPost:", "\npost:", "\nNow analyze", "\nExamples"]
    )
    response_text = output["choices"][0]["text"].strip()
    categories = clean_text_list(response_text.split(","))
    return deduplicate_and_fill(categories, desired_count=3)

def get_top_important_keywords(core_categories, keywords, top_n=6, similarity_threshold=0.8):
    core_docs = [nlp(cat) for cat in core_categories]
    selected = []
    seen = []

    for kw in keywords:
        kw_doc = nlp(kw)

        # Too similar to core categories
        if any(kw_doc.similarity(core_doc) >= similarity_threshold for core_doc in core_docs):
            continue

        # Semantic duplicate among keywords
        if any(kw_doc.similarity(nlp(existing)) >= similarity_threshold for existing in seen):
            continue

        # Filter weak/generic terms
        if len(kw) <= 2 or kw.lower() in {"thing", "people", "person", "area", "way", "time", "life"}:
            continue

        if kw_doc.vector_norm < 2.0:
            continue

        selected.append(kw)
        seen.append(kw)

        if len(selected) == top_n:
            break

    return selected

@app.route("/analyze", methods=[ "POST"])
def analyze_post():
    data = request.get_json()
    sentence = data.get("sentence", "").strip()

    if not sentence:
        return jsonify({"error": "Please provide a valid sentence."}), 400

    # Core categories from LLaMA
    core_categories = get_core_context(sentence)

    # Spell-checked input for spaCy keyword extraction
    corrected_sentence = correct_spelling(sentence)
    noun_terms = extract_nouns_and_proper_nouns(corrected_sentence)

    # Filter and select top important semantic keywords
    top_keywords = get_top_important_keywords(core_categories, noun_terms, top_n=6)

    # Merge core + spaCy tags (semantic deduplicated), total max = 9
    final_tags = list(core_categories)
    for kw in top_keywords:
        if len(final_tags) == 9:
            break
        if not any(nlp(kw).similarity(nlp(existing)) >= 0.8 for existing in final_tags):
            final_tags.append(kw)

    return jsonify({
        "original_sentence": sentence,
        "corrected_for_spacy": corrected_sentence,
        "core_categories": core_categories,
        "spaCy_keywords": top_keywords,
        "final_tags": final_tags
    })

if __name__ == "__main__":
       app.run(host="127.0.0.1", port=5000, debug=True)